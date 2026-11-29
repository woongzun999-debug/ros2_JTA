#!/usr/bin/env python3
"""Pi 5 WebUI(:9999) 브릿지 기반 ros2_JTA 독립 텔레그램 봇 데몬.

외부 pip 패키지 없이 Python 3 표준 라이브러리만으로 동작하며,
허용된 chat_id 화이트리스트 기반으로만 명령을 수락합니다.
"""

from __future__ import annotations

import json
import logging
import os
import signal
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("jta_telegram_bot")


def load_env_file(path: str) -> None:
    """간단한 KEY=VALUE 형식의 env 파일을 os.environ에 주입 (기존 env 우선)."""
    if not path or not os.path.isfile(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = val
    except Exception as exc:
        logger.warning("env 파일 로드 실패 (%s): %s", path, exc)


class WebUIClient:
    """로컬 WebUI(:9999) HTTP API 클라이언트."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def get_json(self, path: str, timeout: float = 4.0) -> tuple[bool, dict[str, Any] | str]:
        url = f"{self.base_url}{path}"
        req = urllib.request.Request(url, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return True, json.loads(raw)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
            return False, f"HTTP {exc.code}: {body[:200]}"
        except Exception as exc:
            return False, str(exc)

    def post_json(
        self, path: str, payload: dict[str, Any] | None = None, timeout: float = 6.0
    ) -> tuple[bool, dict[str, Any] | str]:
        url = f"{self.base_url}{path}"
        body = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return True, json.loads(raw)
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
            try:
                return False, json.loads(err_body)
            except Exception:
                return False, f"HTTP {exc.code}: {err_body[:200]}"
        except Exception as exc:
            return False, str(exc)

    def get_snapshot(self, timeout: float = 4.0) -> tuple[bool, bytes | str]:
        url = f"{self.base_url}/api/snapshot"
        req = urllib.request.Request(url, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return True, resp.read()
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
            return False, f"HTTP {exc.code}: {err_body[:200]}"
        except Exception as exc:
            return False, str(exc)


class TelegramClient:
    """표준 라이브러리 urllib 기반 경량 Telegram Bot API 클라이언트."""

    def __init__(self, token: str) -> None:
        self.base_url = f"https://api.telegram.org/bot{token}"

    def _post_json(
        self, method: str, payload: dict[str, Any], timeout: float = 15.0
    ) -> dict[str, Any] | None:
        url = f"{self.base_url}/{method}"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace"))
        except Exception as exc:
            logger.warning("Telegram %s 호출 실패: %s", method, exc)
            return None

    def get_updates(self, offset: int, timeout_sec: int = 25) -> list[dict[str, Any]]:
        res = self._post_json(
            "getUpdates",
            {
                "offset": offset,
                "timeout": timeout_sec,
                "allowed_updates": ["message", "callback_query"],
            },
            timeout=float(timeout_sec + 10),
        )
        if not res or not res.get("ok"):
            return []
        return res.get("result", [])

    def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict[str, Any] | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text[:4096],
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        self._post_json("sendMessage", payload, timeout=10.0)

    def answer_callback(self, callback_id: str, text: str = "") -> None:
        payload: dict[str, Any] = {"callback_query_id": callback_id}
        if text:
            payload["text"] = text[:180]
        self._post_json("answerCallbackQuery", payload, timeout=8.0)

    def _send_media(
        self,
        method: str,
        field_name: str,
        filename: str,
        content_type: str,
        chat_id: int,
        payload_bytes: bytes,
        caption: str = "",
        extra_fields: dict[str, str] | None = None,
        timeout: float = 20.0,
    ) -> bool:
        boundary = f"----JtaTgBoundary{uuid.uuid4().hex}"
        parts: list[bytes] = []

        def _add_field(name: str, value: str) -> None:
            parts.append(f"--{boundary}\r\n".encode("ascii"))
            parts.append(
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode(
                    "utf-8"
                )
            )

        _add_field("chat_id", str(chat_id))
        if caption:
            _add_field("caption", caption[:1024])
        if extra_fields:
            for k, v in extra_fields.items():
                _add_field(k, v)

        parts.append(f"--{boundary}\r\n".encode("ascii"))
        parts.append(
            (
                f'Content-Disposition: form-data; name="{field_name}"; filename="{filename}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n"
            ).encode("ascii")
        )
        parts.append(payload_bytes)
        parts.append(f"\r\n--{boundary}--\r\n".encode("ascii"))
        body = b"".join(parts)

        req = urllib.request.Request(
            f"{self.base_url}/{method}",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                res = json.loads(resp.read().decode("utf-8", errors="replace"))
                return bool(res.get("ok"))
        except Exception as exc:
            logger.warning("Telegram %s 실패: %s", method, exc)
            return False

    def send_photo(self, chat_id: int, jpeg_bytes: bytes, caption: str = "") -> bool:
        return self._send_media(
            method="sendPhoto",
            field_name="photo",
            filename="snapshot.jpg",
            content_type="image/jpeg",
            chat_id=chat_id,
            payload_bytes=jpeg_bytes,
            caption=caption,
            timeout=15.0,
        )

    def send_video(
        self,
        chat_id: int,
        mp4_bytes: bytes,
        caption: str = "",
        width: int = 640,
        height: int = 480,
        duration: int = 5,
    ) -> bool:
        return self._send_media(
            method="sendVideo",
            field_name="video",
            filename="clip.mp4",
            content_type="video/mp4",
            chat_id=chat_id,
            payload_bytes=mp4_bytes,
            caption=caption,
            extra_fields={
                "width": str(width),
                "height": str(height),
                "duration": str(duration),
                "supports_streaming": "true",
            },
            timeout=30.0,
        )


def build_main_keyboard() -> dict[str, Any]:
    """텔레그램 인라인 빠른 제어 버튼."""
    return {
        "inline_keyboard": [
            [
                {"text": "📊 상태", "callback_data": "cmd:status"},
                {"text": "📷 스냅샷", "callback_data": "cmd:photo"},
                {"text": "🎬 5초 영상", "callback_data": "cmd:clip"},
            ],
            [
                {"text": "▶️ 순찰 시작", "callback_data": "cmd:patrol_start"},
                {"text": "⏹ 순찰 정지", "callback_data": "cmd:patrol_stop"},
            ],
            [
                {"text": "🔌 충전소 복귀", "callback_data": "cmd:dock"},
                {"text": "🛑 비상정지", "callback_data": "cmd:estop"},
            ],
        ]
    }


def format_status_text(health: dict[str, Any], map_state: dict[str, Any] | None = None) -> str:
    """WebUI /api/health + /api/map/state 데이터를 간결한 한국어 요약으로 포맷."""
    pi5 = health.get("tier1_pi5", {})
    opencr = health.get("tier1_opencr", {})
    jetson = health.get("tier2_jetson", {})
    patrol_status = health.get("patrol_status", "UNKNOWN")
    nav_mode = health.get("nav_mode", "UNKNOWN")

    pi5_v = pi5.get("voltage", 0.0)
    pi5_t = pi5.get("temp", 0.0)
    pi5_throt = pi5.get("throttled", "-")

    ocr_v = opencr.get("voltage", 0.0)
    ocr_torque = "ON" if opencr.get("torque") else "OFF"

    j_stat = jetson.get("status", "WAIT")
    j_ram = f"{jetson.get('ram_used', '--')}/{jetson.get('ram_total', '--')}"
    j_temp = jetson.get("temp")
    j_temp_str = f"{j_temp}°C" if j_temp is not None else "-"

    lines = [
        "🤖 ros2_JTA 상태 브리핑",
        f"• 순찰/주행: {patrol_status} (모드: {nav_mode})",
        f"• Pi 5: {pi5.get('status', 'WAIT')} | {pi5_v:.2f}V | {pi5_t:.1f}°C | {pi5_throt}",
        f"• OpenCR: {opencr.get('status', 'WAIT')} | {ocr_v:.2f}V | 토크 {ocr_torque}",
        f"• Jetson: {j_stat} | RAM {j_ram} | {j_temp_str}",
    ]
    if map_state and map_state.get("robot_pose"):
        pose = map_state["robot_pose"]
        lines.append(f"• 위치: x={pose.get('x', 0):.2f}m, y={pose.get('y', 0):.2f}m")
    return "\n".join(lines)


class JtaTelegramBridge:
    """텔레그램 명령 처리 및 백그라운드 상태 알림 루프."""

    def __init__(
        self,
        tg: TelegramClient,
        webui: WebUIClient,
        allowed_chat_ids: set[int],
        poll_interval_sec: float = 2.0,
    ) -> None:
        self.tg = tg
        self.webui = webui
        self.allowed_chat_ids = allowed_chat_ids
        self.poll_interval_sec = max(1.0, poll_interval_sec)
        self.stop_event = threading.Event()

        self._prev_patrol_status = ""
        self._prev_person_state = ""
        self._last_person_alert_ts = 0.0
        self._last_low_volt_alert_ts = 0.0
        self._last_estop_alert_ts = 0.0
        self._webui_down = False
        self._clip_lock = threading.Lock()

    def broadcast_text(self, text: str) -> None:
        for cid in self.allowed_chat_ids:
            self.tg.send_message(cid, text)

    def broadcast_photo_or_text(self, caption: str) -> None:
        ok_img, img_or_err = self.webui.get_snapshot(timeout=4.0)
        for cid in self.allowed_chat_ids:
            if ok_img and isinstance(img_or_err, bytes):
                sent = self.tg.send_photo(cid, img_or_err, caption=caption)
                if sent:
                    continue
            self.tg.send_message(cid, caption)

    def monitor_loop(self) -> None:
        """WebUI 상태를 주기적으로 확인해 중요 이벤트를 텔레그램으로 푸시."""
        logger.info("백그라운드 알림 모니터 시작 (주기=%.1fs)", self.poll_interval_sec)
        while not self.stop_event.is_set():
            ok_h, health = self.webui.get_json("/api/health", timeout=3.5)
            ok_y, yolo = self.webui.get_json("/api/yolo", timeout=3.5)

            if not ok_h or not isinstance(health, dict):
                if not self._webui_down:
                    self._webui_down = True
                    logger.warning("WebUI(:9999) 연결 끊김: %s", health)
                self.stop_event.wait(min(10.0, self.poll_interval_sec * 3))
                continue

            if self._webui_down:
                self._webui_down = False
                self.broadcast_text("✅ WebUI(:9999) 연결이 복구되었습니다.")

            now = time.monotonic()
            patrol_status = str(health.get("patrol_status", "IDLE"))
            opencr = health.get("tier1_opencr", {})
            ocr_volt = float(opencr.get("voltage", 0.0) or 0.0)

            # 1. 사람 근접 감지 / 추종 알림 (45초 쿨다운)
            person_state = ""
            if ok_y and isinstance(yolo, dict):
                person_state = str(yolo.get("person_countdown", {}).get("state", ""))
            following_now = patrol_status.startswith("FOLLOWING") or person_state == "FOLLOWING"
            following_prev = (
                self._prev_patrol_status.startswith("FOLLOWING")
                or self._prev_person_state == "FOLLOWING"
            )
            if following_now and not following_prev and (now - self._last_person_alert_ts > 45.0):
                self._last_person_alert_ts = now
                self.broadcast_photo_or_text(
                    f"🚨 [사람 근접 감지]\n상태: {patrol_status} | OpenCR: {ocr_volt:.2f}V"
                )

            # 2. 저전압 자동 복귀 / 도킹 알림 (60초 쿨다운)
            low_volt_now = (9.0 < ocr_volt <= 10.5) or patrol_status in ("DOCK_RETURN", "DOCKED")
            low_volt_prev = self._prev_patrol_status in ("DOCK_RETURN", "DOCKED")
            if (
                low_volt_now
                and not low_volt_prev
                and (now - self._last_low_volt_alert_ts > 60.0)
            ):
                self._last_low_volt_alert_ts = now
                self.broadcast_text(
                    f"🔋 [저전압 / 충전소 복귀 알림]\nOpenCR 전압: {ocr_volt:.2f}V\n상태: {patrol_status}"
                )

            # 3. 비상정지(ESTOP) 전환 알림 (45초 쿨다운)
            estop_now = patrol_status.startswith("ESTOP")
            estop_prev = self._prev_patrol_status.startswith("ESTOP")
            if estop_now and not estop_prev and (now - self._last_estop_alert_ts > 45.0):
                self._last_estop_alert_ts = now
                self.broadcast_photo_or_text(
                    f"🛑 [비상정지(E-Stop) 발생]\n상태: {patrol_status} | OpenCR: {ocr_volt:.2f}V"
                )

            self._prev_patrol_status = patrol_status
            self._prev_person_state = person_state
            self.stop_event.wait(self.poll_interval_sec)

    def _cmd_status(self, chat_id: int) -> None:
        ok_h, health = self.webui.get_json("/api/health", timeout=4.0)
        if not ok_h or not isinstance(health, dict):
            self.tg.send_message(chat_id, f"⚠️ WebUI 상태 조회 실패: {health}")
            return
        ok_m, map_state = self.webui.get_json("/api/map/state?v=-1", timeout=4.0)
        text = format_status_text(health, map_state if ok_m and isinstance(map_state, dict) else None)
        self.tg.send_message(chat_id, text, reply_markup=build_main_keyboard())

    def _cmd_photo(self, chat_id: int) -> None:
        ok, img_or_err = self.webui.get_snapshot(timeout=4.0)
        if not ok or not isinstance(img_or_err, bytes):
            self.tg.send_message(chat_id, f"⚠️ 스냅샷 획득 실패: {img_or_err}")
            return
        ok_h, health = self.webui.get_json("/api/health", timeout=3.0)
        patrol_status = health.get("patrol_status", "-") if ok_h and isinstance(health, dict) else "-"
        caption = f"📷 현재 카메라 ({time.strftime('%H:%M:%S')}) | 상태: {patrol_status}"
        if not self.tg.send_photo(chat_id, img_or_err, caption=caption):
            self.tg.send_message(chat_id, "⚠️ 텔레그램 사진 전송에 실패했습니다.")

    def _cmd_estop(self, chat_id: int) -> None:
        ok, res = self.webui.post_json("/api/estop", {}, timeout=6.0)
        msg = res.get("message", res) if isinstance(res, dict) else res
        prefix = "🛑 비상정지 실행" if ok else "⚠️ 비상정지 요청 실패"
        self.tg.send_message(chat_id, f"{prefix}\n{msg}")

    def _cmd_patrol(self, chat_id: int, arg: str) -> None:
        arg_low = arg.strip().lower()
        if arg_low in ("start", "on", "시작"):
            ok, res = self.webui.post_json("/api/patrol", {"enable": True}, timeout=6.0)
            msg = res.get("message", res) if isinstance(res, dict) else res
            self.tg.send_message(chat_id, f"{'▶️ 순찰 시작' if ok else '⚠️ 실패'}\n{msg}")
        elif arg_low in ("stop", "off", "정지", "중지"):
            ok, res = self.webui.post_json("/api/patrol", {"enable": False}, timeout=6.0)
            msg = res.get("message", res) if isinstance(res, dict) else res
            self.tg.send_message(chat_id, f"{'⏹ 순찰 정지' if ok else '⚠️ 실패'}\n{msg}")
        else:
            self.tg.send_message(
                chat_id,
                "사용법: /patrol start 또는 /patrol stop",
                reply_markup=build_main_keyboard(),
            )

    def _cmd_dock(self, chat_id: int) -> None:
        ok, res = self.webui.post_json("/api/nav_dock", {}, timeout=6.0)
        msg = res.get("message", res) if isinstance(res, dict) else res
        self.tg.send_message(chat_id, f"{'🔌 충전소 복귀 시작' if ok else '⚠️ 복귀 실패'}\n{msg}")

    def _cmd_vlm(self, chat_id: int, prompt: str) -> None:
        q = prompt.strip() or "현재 카메라 화면에 보이는 상황을 2문장 이내로 요약해줘."
        ok, res = self.webui.post_json("/api/vlm/ask", {"prompt": q}, timeout=6.0)
        if not ok or not isinstance(res, dict):
            msg = res.get("message", res) if isinstance(res, dict) else res
            self.tg.send_message(chat_id, f"⚠️ VLM 질의 실패: {msg}")
            return

        seq_before = int(res.get("seq_before", 0))
        self.tg.send_message(chat_id, f"🧠 VLM 분석 중...\n질문: {q}")

        deadline = time.monotonic() + 25.0
        while time.monotonic() < deadline and not self.stop_event.is_set():
            time.sleep(1.0)
            ok_h, health = self.webui.get_json("/api/health", timeout=3.0)
            if not ok_h or not isinstance(health, dict):
                continue
            vlm_resp = health.get("vlm_response", {})
            if int(vlm_resp.get("seq", 0)) > seq_before:
                answer = str(vlm_resp.get("text", "")).strip() or "(응답 없음)"
                self.tg.send_message(chat_id, f"👁️ VLM 응답:\n{answer}")
                return
        self.tg.send_message(chat_id, "⏱️ VLM 응답 대기 시간이 초과되었습니다 (25초).")

    def _cmd_say(self, chat_id: int, text: str) -> None:
        cleaned = text.strip()
        if not cleaned:
            self.tg.send_message(chat_id, "사용법: /say 안녕하세요 순찰 중입니다")
            return
        ok, res = self.webui.post_json("/api/tts/say", {"text": cleaned}, timeout=5.0)
        msg = res.get("message", res) if isinstance(res, dict) else res
        self.tg.send_message(chat_id, f"{'🔊 발화 요청 완료' if ok else '⚠️ 발화 실패'}\n{msg}")

    def _cmd_clip(self, chat_id: int, arg: str = "") -> None:
        """현재 카메라 화면을 N초(기본 5초, 2~10초) 동안 10fps MP4로 녹화해 전송."""
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.tg.send_message(chat_id, "⚠️ OpenCV(cv2)가 설치되지 않아 영상을 생성할 수 없습니다.")
            return

        if not self._clip_lock.acquire(blocking=False):
            self.tg.send_message(chat_id, "⏳ 이미 다른 영상을 녹화 중입니다. 잠시 후 다시 시도해 주세요.")
            return

        tmp_path = ""
        writer = None
        try:
            sec = 5
            if arg.strip():
                try:
                    sec = max(2, min(10, int(arg.strip())))
                except ValueError:
                    sec = 5

            self.tg.send_message(chat_id, f"🎬 {sec}초 현장 영상 녹화 시작...")
            fps = 10.0
            interval = 1.0 / fps
            end_ts = time.monotonic() + sec
            frame_count = 0
            width, height = 640, 480

            with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tf:
                tmp_path = tf.name

            while time.monotonic() < end_ts and not self.stop_event.is_set():
                t0 = time.monotonic()
                ok_img, img_or_err = self.webui.get_snapshot(timeout=1.5)
                if ok_img and isinstance(img_or_err, bytes):
                    arr = np.frombuffer(img_or_err, dtype=np.uint8)
                    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
                    if frame is not None:
                        if writer is None:
                            height, width = frame.shape[:2]
                            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                            writer = cv2.VideoWriter(tmp_path, fourcc, fps, (width, height))
                            if not writer.isOpened():
                                self.tg.send_message(chat_id, "⚠️ MP4 인코더 초기화에 실패했습니다.")
                                return
                        writer.write(frame)
                        frame_count += 1
                elapsed = time.monotonic() - t0
                if elapsed < interval:
                    time.sleep(interval - elapsed)

            if writer is not None:
                writer.release()
                writer = None

            if frame_count == 0 or not os.path.isfile(tmp_path):
                self.tg.send_message(chat_id, "⚠️ 카메라 프레임을 획득하지 못했습니다.")
                return

            with open(tmp_path, "rb") as f:
                mp4_bytes = f.read()

            ok_h, health = self.webui.get_json("/api/health", timeout=3.0)
            patrol_status = health.get("patrol_status", "-") if ok_h and isinstance(health, dict) else "-"
            caption = f"🎬 현장 영상 ({sec}초, {frame_count}프레임) | 상태: {patrol_status}"
            if not self.tg.send_video(
                chat_id,
                mp4_bytes,
                caption=caption,
                width=width,
                height=height,
                duration=sec,
            ):
                self.tg.send_message(chat_id, "⚠️ 텔레그램 영상 전송에 실패했습니다.")
        finally:
            if writer is not None:
                writer.release()
            if tmp_path and os.path.isfile(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            self._clip_lock.release()

    def _handle_text(self, chat_id: int, text: str) -> None:
        raw = text.strip()
        if not raw.startswith("/"):
            return
        parts = raw.split(maxsplit=1)
        cmd = parts[0].split("@", 1)[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd in ("/start", "/help"):
            help_text = (
                "🤖 ros2_JTA 원격 관제 봇\n"
                "• /status — 로봇/Jetson/배터리 상태\n"
                "• /photo — 현재 카메라 스냅샷\n"
                "• /clip [초] — 현장 짧은 동영상 녹화 (기본 5초, 최대 10초)\n"
                "• /patrol start | stop — 자율 순찰 제어\n"
                "• /dock — 충전소(DOCK) 복귀\n"
                "• /estop — 즉시 비상정지\n"
                "• /vlm <질문> — Jetson VLM 상황 질의\n"
                "• /say <멘트> — 로봇 스피커 TTS 발화"
            )
            self.tg.send_message(chat_id, help_text, reply_markup=build_main_keyboard())
        elif cmd == "/status":
            self._cmd_status(chat_id)
        elif cmd == "/photo":
            self._cmd_photo(chat_id)
        elif cmd == "/estop":
            self._cmd_estop(chat_id)
        elif cmd == "/patrol":
            self._cmd_patrol(chat_id, arg)
        elif cmd == "/dock":
            self._cmd_dock(chat_id)
        elif cmd == "/vlm":
            threading.Thread(
                target=self._cmd_vlm, args=(chat_id, arg), daemon=True
            ).start()
        elif cmd == "/say":
            self._cmd_say(chat_id, arg)
        elif cmd == "/clip":
            threading.Thread(
                target=self._cmd_clip, args=(chat_id, arg), daemon=True
            ).start()
        else:
            self.tg.send_message(chat_id, "알 수 없는 명령입니다. /help 를 입력해 주세요.")

    def _handle_callback(self, cb: dict[str, Any]) -> None:
        cb_id = str(cb.get("id", ""))
        msg = cb.get("message", {})
        chat_id = int(msg.get("chat", {}).get("id", 0))
        if chat_id not in self.allowed_chat_ids:
            self.tg.answer_callback(cb_id, "권한이 없습니다.")
            return

        data = str(cb.get("data", ""))
        self.tg.answer_callback(cb_id)
        if data == "cmd:status":
            self._cmd_status(chat_id)
        elif data == "cmd:photo":
            self._cmd_photo(chat_id)
        elif data == "cmd:clip":
            threading.Thread(
                target=self._cmd_clip, args=(chat_id, ""), daemon=True
            ).start()
        elif data == "cmd:patrol_start":
            self._cmd_patrol(chat_id, "start")
        elif data == "cmd:patrol_stop":
            self._cmd_patrol(chat_id, "stop")
        elif data == "cmd:dock":
            self._cmd_dock(chat_id)
        elif data == "cmd:estop":
            self._cmd_estop(chat_id)

    def run(self) -> None:
        mon_thread = threading.Thread(target=self.monitor_loop, daemon=True)
        mon_thread.start()

        offset = 0
        logger.info("Telegram Long Polling 시작 (허용 chat_id: %s)", sorted(self.allowed_chat_ids))
        while not self.stop_event.is_set():
            updates = self.tg.get_updates(offset=offset, timeout_sec=25)
            for upd in updates:
                offset = max(offset, int(upd.get("update_id", 0)) + 1)
                if "callback_query" in upd:
                    self._handle_callback(upd["callback_query"])
                elif "message" in upd:
                    msg = upd["message"]
                    chat_id = int(msg.get("chat", {}).get("id", 0))
                    if chat_id not in self.allowed_chat_ids:
                        logger.warning("미등록 chat_id 접근 차단: %s", chat_id)
                        continue
                    text = msg.get("text")
                    if text:
                        self._handle_text(chat_id, text)


def parse_allowed_chats(raw: str) -> set[int]:
    result: set[int] = set()
    for token in raw.split(","):
        t = token.strip()
        if not t:
            continue
        try:
            result.add(int(t))
        except ValueError:
            logger.warning("잘못된 chat_id 무시: %s", t)
    return result


def main() -> int:
    env_file = os.environ.get("JTA_TG_ENV_FILE", os.path.expanduser("~/.config/jta_telegram.env"))
    load_env_file(env_file)

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token or token == "YOUR_BOT_TOKEN_HERE":
        logger.error("TELEGRAM_BOT_TOKEN이 설정되지 않았습니다 (%s).", env_file)
        return 1

    allowed_ids = parse_allowed_chats(os.environ.get("TELEGRAM_ALLOWED_CHAT_IDS", ""))
    if not allowed_ids:
        logger.error("TELEGRAM_ALLOWED_CHAT_IDS가 비어 있습니다. 보안을 위해 최소 1개 이상 필요합니다.")
        return 1

    webui_url = os.environ.get("JTA_WEBUI_URL", "http://127.0.0.1:9999").strip()
    poll_sec = float(os.environ.get("JTA_TG_POLL_INTERVAL_SEC", "2.0"))

    bridge = JtaTelegramBridge(
        tg=TelegramClient(token),
        webui=WebUIClient(webui_url),
        allowed_chat_ids=allowed_ids,
        poll_interval_sec=poll_sec,
    )

    def _on_signal(signum: int, _frame: Any) -> None:
        logger.info("종료 시그널 수신 (%s), 봇을 안전 종료합니다.", signum)
        bridge.stop_event.set()

    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)

    bridge.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
