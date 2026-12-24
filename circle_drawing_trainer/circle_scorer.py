# SPDX-FileCopyrightText: 2026 Haruto KINJO
# SPDX-License-Identifier: BSD-3-Clause

import math
import statistics

import rclpy
from geometry_msgs.msg import Polygon
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float32, String

SAMPLES = 100           # 採点に使う点の数
UNEVEN_WEIGHT = 200.0   # 半径のばらつきに対する減点の強さ
GAP_WEIGHT = 20.0       # 始点と終点のずれに対する減点の強さ


def resample(points, n):
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    step = sum(lengths) / n
    result = []
    i = 0
    passed = 0.0        # i番目の線分の始点までの長さ
    for k in range(n):
        target = k * step
        while i < len(lengths) - 1 and passed + lengths[i] < target:
            passed += lengths[i]
            i += 1
        t = (target - passed) / lengths[i] if lengths[i] > 0 else 0.0
        (x0, y0), (x1, y1) = points[i], points[i + 1]
        result.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return result


def evaluate(points):
    points = [p for p in points if math.isfinite(p[0]) and math.isfinite(p[1])]
    if len(points) < 3:
        return 0.0, '点が少なすぎます。円を描いてください。'

    samples = resample(points, SAMPLES)
    xs = [p[0] for p in samples]
    ys = [p[1] for p in samples]
    center = (statistics.mean(xs), statistics.mean(ys))
    distances = [math.dist(center, p) for p in samples]
    radius = statistics.mean(distances)
    if radius == 0:
        return 0.0, '線が動いていません。円を描いてください。'

    length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    if length > 1.5 * 2 * math.pi * radius:
        return 0.0, '線が長すぎます。1周だけ描いてください。'

    uneven = statistics.pstdev(distances) / radius
    gap = math.dist(points[0], points[-1]) / radius
    score = max(0.0, 100.0 - UNEVEN_WEIGHT * uneven - GAP_WEIGHT * gap)

    advice = []
    width = max(xs) - min(xs)
    height = max(ys) - min(ys)
    if gap > 0.3:
        advice.append('終点を始点に近づけましょう。')
    elif width > height * 1.1:
        advice.append('横長です。縦に広げましょう。')
    elif height > width * 1.1:
        advice.append('縦長です。横に広げましょう。')
    if not advice and uneven > 0.05:
        advice.append('半径が一定になるように描きましょう。')
    if not advice:
        advice.append('綺麗な円です。')
    return score, ''.join(advice)


class CircleScorer(Node):
    def __init__(self):
        super().__init__('circle_scorer')
        self.score_pub = self.create_publisher(Float32, 'circle_score', 10)
        self.advice_pub = self.create_publisher(String, 'circle_advice', 10)
        self.sub = self.create_subscription(Polygon, 'stroke', self.cb, 10)

    def cb(self, msg):
        score, advice = evaluate([(p.x, p.y) for p in msg.points])
        self.score_pub.publish(Float32(data=score))
        self.advice_pub.publish(String(data=advice))
        self.get_logger().info('%.1f点 %s' % (score, advice))


def main():
    rclpy.init()
    node = CircleScorer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
