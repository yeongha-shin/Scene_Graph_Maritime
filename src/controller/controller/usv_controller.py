#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
import sys
import termios
import tty
import time


class USVController(Node):

    def __init__(self):
        super().__init__('usv_controller')

        # Publishers (thrust)
        self.left_thrust_pub = self.create_publisher(
            Float64, '/usv/left/thrust/cmd_thrust', 10)
        self.right_thrust_pub = self.create_publisher(
            Float64, '/usv/right/thrust/cmd_thrust', 10)

        # Publishers (joint angle)
        self.left_joint_pub = self.create_publisher(
            Float64, '/usv/left/thrust/joint/cmd_pos', 10)
        self.right_joint_pub = self.create_publisher(
            Float64, '/usv/right/thrust/joint/cmd_pos', 10)

        # Control states
        self.left_thrust = 0.0
        self.right_thrust = 0.0
        self.joint_angle = 0.0   # -1 (left), +1 (right)

        # Limits & increments
        self.max_thrust = 200.0
        self.max_angle = 1.57
        self.max_thrust_diff = 10.0
        self.thrust_step = 10.0
        self.turn_step = 2.0

        self.turn_step_ang = 0.5

        self.get_logger().info(
            "USV Thrust + Joint Controller Started\n"
            "W/S: Forward / Backward\n"
            "A: Turn Left  (joint = -1)\n"
            "D: Turn Right (joint = +1)\n"
            "Space: Stop & Center Joint\n"
            "Q: Quit"
        )

    def check_thrust_diff(self, left_candidate, right_candidate):
        diff = abs(left_candidate - right_candidate)
        return diff <= self.max_thrust_diff

    def publish_cmd(self):
        lt = Float64()
        rt = Float64()
        lj = Float64()
        rj = Float64()

        lt.data = self.left_thrust
        rt.data = self.right_thrust
        lj.data = self.joint_angle
        rj.data = self.joint_angle

        self.left_thrust_pub.publish(lt)
        self.right_thrust_pub.publish(rt)
        self.left_joint_pub.publish(lj)
        self.right_joint_pub.publish(rj)

    def print_state(self):
        self.get_logger().info(
            f"Left Thrust: {self.left_thrust:.1f} | "
            f"Right Thrust: {self.right_thrust:.1f} | "
            f"Joint: {self.joint_angle:.1f}"
        )

    def run(self):
        settings = termios.tcgetattr(sys.stdin)
        try:
            tty.setraw(sys.stdin.fileno())

            while rclpy.ok():
                key = sys.stdin.read(1)

                prev_left = self.left_thrust
                prev_right = self.right_thrust
                prev_joint = self.joint_angle

                if key == 'w':
                    self.left_thrust = min(
                        self.left_thrust + self.thrust_step, self.max_thrust)
                    self.right_thrust = min(
                        self.right_thrust + self.thrust_step, self.max_thrust)

                elif key == 's':
                    self.left_thrust = max(
                        self.left_thrust - self.thrust_step, -self.max_thrust)
                    self.right_thrust = max(
                        self.right_thrust - self.thrust_step, -self.max_thrust)

                elif key == 'a':
                    new_left = self.left_thrust - self.turn_step
                    new_right = self.right_thrust

                    if self.check_thrust_diff(new_left, new_right):
                        self.left_thrust = new_left
                    else:
                        self.get_logger().warn(
                            "ERROR: max_thrust_diff exceeded (LEFT turn ignored) !"
                        )
                    # self.joint_angle = min(
                    #     self.joint_angle + self.turn_step_ang, self.max_angle)

                elif key == 'd':
                    new_left = self.left_thrust
                    new_right = self.right_thrust - self.turn_step

                    if self.check_thrust_diff(new_left, new_right):
                        self.right_thrust = new_right
                    else:
                        self.get_logger().warn(
                            "ERROR: max_thrust_diff exceeded (RIGHT turn ignored) ! "
                        )
                    # self.joint_angle = max(
                    #     self.joint_angle - self.turn_step_ang, -self.max_angle)

                elif key == ' ':
                    self.left_thrust = 0.0
                    self.right_thrust = 0.0

                elif key == 'x':
                    self.joint_angle = 0.0

                elif key == 'q':
                    break

                if (self.left_thrust != prev_left or
                    self.right_thrust != prev_right or
                    self.joint_angle != prev_joint):
                    self.print_state()

                self.publish_cmd()
                time.sleep(0.05)

        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
            self.get_logger().info("Teleop stopped")


def main():
    rclpy.init()
    node = USVController()
    node.run()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
