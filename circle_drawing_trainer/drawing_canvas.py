# SPDX-FileCopyrightText: 2026 Haruto KINJO
# SPDX-License-Identifier: BSD-3-Clause

import tkinter

import rclpy
from geometry_msgs.msg import Point32, Polygon
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32, String

SIZE = 500          # 描画する領域の1辺の長さ（ピクセル）
POLL_MS = 20        # ROS 2の通信を処理する間隔（ミリ秒）


class DrawingCanvas(Node):
    def __init__(self, root):
        super().__init__('drawing_canvas')
        self.root = root
        self.points = []

        self.score_text = tkinter.StringVar(value='')
        self.advice_text = tkinter.StringVar(
            value='マウスの左ボタンを押したまま、円を描いてください。')
        root.title('circle_drawing_trainer')
        root.resizable(False, False)
        tkinter.Label(root, textvariable=self.score_text, font=('', 24)).pack()
        tkinter.Label(root, textvariable=self.advice_text, font=('', 12)).pack()
        self.canvas = tkinter.Canvas(root, width=SIZE, height=SIZE, bg='white')
        self.canvas.pack()
        self.canvas.bind('<ButtonPress-1>', self.start_stroke)
        self.canvas.bind('<B1-Motion>', self.extend_stroke)
        self.canvas.bind('<ButtonRelease-1>', self.finish_stroke)

        self.stroke_pub = self.create_publisher(Polygon, 'stroke', 10)
        self.score_sub = self.create_subscription(
            Float32, 'circle_score', self.show_score, 10)
        self.advice_sub = self.create_subscription(
            String, 'circle_advice', self.show_advice, 10)
        root.after(POLL_MS, self.poll)

    def start_stroke(self, event):
        self.canvas.delete('all')
        self.points = [(event.x, event.y)]

    def extend_stroke(self, event):
        x, y = self.points[-1]
        self.canvas.create_line(x, y, event.x, event.y, width=4, capstyle='round')
        self.points.append((event.x, event.y))

    def finish_stroke(self, event):
        msg = Polygon()
        msg.points = [Point32(x=float(x), y=float(y)) for x, y in self.points]
        self.score_text.set('')
        self.advice_text.set('採点を待っています。')
        self.stroke_pub.publish(msg)

    def show_score(self, msg):
        self.score_text.set('%.1f点' % msg.data)

    def show_advice(self, msg):
        self.advice_text.set(msg.data)

    def poll(self):
        try:
            rclpy.spin_once(self, timeout_sec=0)
        except (KeyboardInterrupt, ExternalShutdownException):
            self.root.destroy()
            return
        self.root.after(POLL_MS, self.poll)


def main():
    rclpy.init()
    root = tkinter.Tk()
    node = DrawingCanvas(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
