# SPDX-FileCopyrightText: 2026 Haruto KINJO
# SPDX-License-Identifier: BSD-3-Clause

import launch
import launch.actions
import launch_ros.actions


def generate_launch_description():
    circle_scorer = launch_ros.actions.Node(
        package='circle_drawing_trainer',
        executable='circle_scorer',
        output='screen',
    )
    drawing_canvas = launch_ros.actions.Node(
        package='circle_drawing_trainer',
        executable='drawing_canvas',
        output='screen',
        on_exit=launch.actions.Shutdown(),   # 画面を閉じたら全体を終了する
    )
    return launch.LaunchDescription([circle_scorer, drawing_canvas])
