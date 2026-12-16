import time

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rclpy.signals import SignalHandlerOptions


SPEED = 0.2
DURATION = 3.0
TOLERANCE = 0.05
TIMEOUT = 60.0


class MotionTest(Node):
    def __init__(self):
        super().__init__('motion_test')
        self.x = None
        self.odom_time = None

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.subscription = self.create_subscription(
            Odometry, '/odom', self.odom_callback, qos
        )

    def odom_callback(self, msg):
        self.x = msg.pose.pose.position.x
        stamp = msg.header.stamp
        self.odom_time = stamp.sec + stamp.nanosec * 1e-9

    def send_speed(self, speed):
        msg = Twist()
        msg.linear.x = speed
        self.publisher.publish(msg)

    def wait_for_odom(self):
        deadline = time.monotonic() + TIMEOUT
        self.get_logger().info('Waiting for /odom and /cmd_vel bridge...')

        while self.x is None or self.publisher.get_subscription_count() == 0:
            if time.monotonic() >= deadline:
                raise TimeoutError('No odometry or command bridge')
            rclpy.spin_once(self, timeout_sec=0.1)

    def drive(self, speed, duration):
        start = self.odom_time
        deadline = time.monotonic() + TIMEOUT
        self.send_speed(speed)

        while self.odom_time - start < duration:
            if time.monotonic() >= deadline:
                raise TimeoutError('Simulation time is not progressing')
            old_time = self.odom_time
            rclpy.spin_once(self, timeout_sec=0.1)
            if self.odom_time < old_time:
                raise RuntimeError('Simulation was reset during the test')
            if self.odom_time != old_time and self.odom_time - start < duration:
                self.send_speed(speed)

        return self.odom_time - start

    def run_test(self):
        self.wait_for_odom()

        self.drive(0.0, 0.5)
        x_init = self.x
        self.get_logger().info(f'Initial position X: {x_init:.4f} m')

        self.get_logger().info(f'Moving at {SPEED} m/s for {DURATION} s')
        elapsed = self.drive(SPEED, DURATION)
        self.drive(0.0, 0.3)
        x_new = self.x

        expected = x_init + SPEED * DURATION
        error = abs(x_new - expected)

        self.get_logger().info(f'Simulation movement time: {elapsed:.3f} s')
        self.get_logger().info(f'Final position X: {x_new:.4f} m')
        self.get_logger().info(f'Distance: {x_new - x_init:.4f} m')
        self.get_logger().info(f'Expected distance: {SPEED * DURATION:.2f} m')
        self.get_logger().info(f'Error: {error:.4f} m (limit {TOLERANCE:.2f} m)')

        assert error <= TOLERANCE, 'Distance is outside the allowed interval'
        self.get_logger().info('TEST PASSED')

    def stop(self):
        if rclpy.ok():
            for _ in range(3):
                self.send_speed(0.0)
                time.sleep(0.05)


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = MotionTest()
    result = 0
    try:
        node.run_test()
    except (AssertionError, TimeoutError, RuntimeError) as error:
        node.get_logger().error(f'TEST FAILED: {error}')
        result = 1
    except KeyboardInterrupt:
        node.get_logger().warn('Test interrupted')
        result = 130
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()

    return result


if __name__ == '__main__':
    raise SystemExit(main())