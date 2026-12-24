# SPDX-FileCopyrightText: 2026 Haruto KINJO
# SPDX-License-Identifier: BSD-3-Clause

import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'circle_drawing_trainer'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Haruto KINJO',
    maintainer_email='kingjoe.haruto@icloud.com',
    description='マウスで描いた円を採点し、改善点を知らせるパッケージ',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'circle_scorer = circle_drawing_trainer.circle_scorer:main',
            'drawing_canvas = circle_drawing_trainer.drawing_canvas:main',
        ],
    },
)
