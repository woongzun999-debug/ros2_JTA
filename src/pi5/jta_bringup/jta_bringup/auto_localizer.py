#!/usr/bin/env python3
"""AMCL 전역 초기 위치 자동 추정(Global Localization) 보조 노드."""

import math
import signal
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
try:
    from rclpy.signals import SignalHandlerOptions
except ImportError:
    SignalHandlerOptions = None
from std_srvs.srv import Empty
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, PoseWithCovarianceStamped


class AutoLocalizerNode(Node):
    """Nav2 기동 시 AMCL 전역 초기화를 수행하고 옵션에 따라 제자리 회전 수렴을 돕는 노드."""

    def __init__(self):
        super().__init__('jta_auto_localizer')
        self.declare_parameter('enable_spin', False)
        self.declare_parameter('angular_speed', 0.40)
        self.declare_parameter('max_spin_sec', 25.0)
        self.declare_parameter('min_spin_sec', 5.0)
        self.declare_parameter('cov_threshold', 0.06)
        self.declare_parameter('yaw_cov_threshold', 0.08)

        self.enable_spin = bool(self.get_parameter('enable_spin').value)
        self.angular_speed = float(self.get_parameter('angular_speed').value)
        self.max_spin_sec = float(self.get_parameter('max_spin_sec').value)
        self.min_spin_sec = float(self.get_parameter('min_spin_sec').value)
        self.cov_threshold = float(self.get_parameter('cov_threshold').value)
        self.yaw_cov_threshold = float(self.get_parameter('yaw_cov_threshold').value)

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.glob_client = self.create_client(Empty, '/reinitialize_global_localization')
        self.nomotion_client = self.create_client(Empty, '/request_nomotion_update')

        amcl_qos = QoSProfile(
            depth=5,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        scan_qos = QoSProfile(
            depth=5,
            reliability=ReliabilityPolicy.BEST_EFFORT,
        )
        self.latest_cov = None
        self.latest_yaw_cov = None
        self.front_dist = 0.0
        self._stop_requested = False
        self.create_subscription(
            PoseWithCovarianceStamped,
            '/amcl_pose',
            self._amcl_pose_cb,
            amcl_qos,
        )
        self.create_subscription(
            LaserScan,
            '/scan',
            self._scan_cb,
            scan_qos,
        )

    def _amcl_pose_cb(self, msg: PoseWithCovarianceStamped):
        cov = msg.pose.covariance
        # x(0), y(7) 및 yaw(35) 공분산으로 수렴 정도 판단
        self.latest_cov = float(cov[0]) + float(cov[7])
        self.latest_yaw_cov = float(cov[35])

    def _scan_cb(self, msg: LaserScan):
        min_d = 9.9
        angle = msg.angle_min
        inc = msg.angle_increment
        for r in msg.ranges:
            norm_angle = math.atan2(math.sin(angle), math.cos(angle))
            if -0.436 <= norm_angle <= 0.436:
                if math.isfinite(r) and msg.range_min < r < msg.range_max and r < min_d:
                    min_d = r
            angle += inc
        self.front_dist = min_d

    def _is_converged(self, elapsed: float) -> bool:
        return (
            elapsed >= self.min_spin_sec
            and self.latest_cov is not None
            and self.latest_cov <= self.cov_threshold
            and self.latest_yaw_cov is not None
            and self.latest_yaw_cov <= self.yaw_cov_threshold
        )

    def stop_robot(self):
        """종료 및 비상 시 /cmd_vel 0.0을 5회 연속 발행하고 DDS 전송 완료까지 대기."""
        stop_msg = Twist()
        for _ in range(5):
            if rclpy.ok():
                self.cmd_pub.publish(stop_msg)
                rclpy.spin_once(self, timeout_sec=0.02)
            time.sleep(0.05)
        time.sleep(0.25)

    def run(self):
        self.get_logger().info('Waiting for /reinitialize_global_localization service...')
        while rclpy.ok() and not self._stop_requested and not self.glob_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Still waiting for AMCL global localization service...')

        if not rclpy.ok() or self._stop_requested:
            return

        # AMCL lifecycle active 안정화를 위해 짧게 대기 후 전역 초기화 호출
        time.sleep(1.5)
        if self._stop_requested:
            return
        future = self.glob_client.call_async(Empty.Request())
        rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)
        self.get_logger().info('Global localization initialized (uniform particles spread).')

        # 회전 전 초기 라이다 스캔으로 1차 파티클 필터링 수행
        if self.nomotion_client.wait_for_service(timeout_sec=2.0):
            for _ in range(5):
                if not rclpy.ok() or self._stop_requested:
                    break
                nm_future = self.nomotion_client.call_async(Empty.Request())
                rclpy.spin_until_future_complete(self, nm_future, timeout_sec=2.0)
                time.sleep(0.25)
            self.get_logger().info('Pre-spin nomotion updates (x5) completed.')

        if not self.enable_spin or self._stop_requested:
            if not self.enable_spin:
                self.get_logger().info(
                    'auto_spin=False: 제자리 회전 없이 대기합니다. (전원선 분리 후 auto_spin:=true 사용)'
                )
            return

        self.get_logger().info(
            f'auto_spin=True: 회전+시차 탐색으로 AMCL 수렴 시작 (최대 {self.max_spin_sec:.1f}s)...'
        )
        start_t = time.monotonic()
        last_nomotion = start_t
        parallax_done = False
        parallax_until = 0.0

        try:
            while rclpy.ok() and not self._stop_requested:
                now = time.monotonic()
                elapsed = now - start_t
                if elapsed >= self.max_spin_sec:
                    break

                # 1차 회전(8s) 후 미수렴 시 전방 안전거리(>=0.55m) 확인 후 2초 짧은 전진으로 시차 확보
                if not parallax_done and elapsed >= 8.0:
                    parallax_done = True
                    if self.front_dist >= 0.55:
                        parallax_until = now + 2.0
                        self.get_logger().info(
                            f'시차(parallax) 확보를 위해 짧은 전진 수행 (전방 {self.front_dist:.2f}m)'
                        )

                twist = Twist()
                if now < parallax_until and self.front_dist >= 0.40:
                    twist.linear.x = 0.10
                else:
                    twist.angular.z = self.angular_speed

                self.cmd_pub.publish(twist)
                if (now - last_nomotion) >= 1.2 and self.nomotion_client.service_is_ready():
                    self.nomotion_client.call_async(Empty.Request())
                    last_nomotion = now

                rclpy.spin_once(self, timeout_sec=0.1)
                if self._is_converged(elapsed):
                    self.get_logger().info(
                        f'AMCL 수렴 완료! (cov_xy={self.latest_cov:.4f} <= {self.cov_threshold}, '
                        f'cov_yaw={self.latest_yaw_cov:.4f} <= {self.yaw_cov_threshold})'
                    )
                    break
        finally:
            self.stop_robot()
            self.get_logger().info('AutoLocalizer 정지 완료 (/cmd_vel 0.0 x5 발행).')


def main(args=None):
    if SignalHandlerOptions is not None:
        rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    else:
        rclpy.init(args=args)
    node = AutoLocalizerNode()

    if SignalHandlerOptions is not None:
        def _on_signal(signum, _frame):
            node._stop_requested = True

        signal.signal(signal.SIGINT, _on_signal)
        signal.signal(signal.SIGTERM, _on_signal)

    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_robot()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
