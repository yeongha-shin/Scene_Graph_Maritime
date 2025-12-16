import rclpy
from rclpy.node import Node
from radar_msgs.msg import RadarScan
import matplotlib.pyplot as plt
import numpy as np


class RadarVisualizer(Node):
    def __init__(self):
        super().__init__('radar_visualizer')

        self.sub = self.create_subscription(
            RadarScan,
            '/usv/slot4/radar/scan',
            self.callback,
            10
        )

        self.get_logger().info("Radar visualizer started, listening to /usv/slot0/radar/scan")

        # Plot setup
        plt.ion()
        self.fig = plt.figure()
        self.ax = self.fig.add_subplot(111, projection='polar')
        self.ax.set_title("Radar Returns")

    def callback(self, msg):
        returns = msg.returns
        if not returns:
            self.get_logger().info("No radar returns in message.")
            return

        azimuths = np.array([ret.azimuth for ret in returns])
        azimuth_rad = np.deg2rad(azimuths)

        ranges = np.array([ret.range for ret in returns])
        elevations = np.array([ret.elevation for ret in returns])  # height 정보 사용

        self.ax.clear()
        self.ax.set_title("Radar Returns (Color: Elevation)")
        sc = self.ax.scatter(azimuth_rad, ranges, c=elevations, cmap='viridis', s=10)
        self.ax.set_rmax(max(ranges) * 1.1)

        # 색상 바 추가
        # cbar = plt.colorbar(sc, ax=self.ax, pad=0.1)
        # cbar.set_label('Elevation (height)')

        plt.draw()
        plt.pause(0.01)


def main(args=None):
    rclpy.init(args=args)
    node = RadarVisualizer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
