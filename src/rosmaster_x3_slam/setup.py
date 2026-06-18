"""Install script for the rosmaster_x3_slam package.

The important part for a launch/asset-only package is the data_files list: it copies
our launch files, configs, URDF, meshes, RViz config, and world into the install
space so `ros2 launch` and `$(find ...)` can find them.
"""

import os
from glob import glob

from setuptools import find_packages, setup

package_name = "rosmaster_x3_slam"


def files_in(subdir):
    """Collect every file under a subdirectory, preserving its folder layout."""
    paths = []
    for path in glob(os.path.join(subdir, "**", "*"), recursive=True):
        if os.path.isfile(path):
            paths.append((os.path.join("share", package_name, os.path.dirname(path)), [path]))
    return paths


data_files = [
    ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
    ("share/" + package_name, ["package.xml"]),
]
# Add launch/, config/, urdf/, meshes/, rviz/, worlds/ recursively.
for folder in ["launch", "config", "urdf", "meshes", "rviz", "worlds"]:
    data_files += files_in(folder)

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=data_files,
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="mo",
    maintainer_email="sawamoha20@gmail.com",
    description="Simple ROSMASTER X3 SLAM demo (Gazebo + slam_toolbox + Nav2).",
    license="BSD-3-Clause",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            # Lets you run:  ros2 run rosmaster_x3_slam arrow_teleop
            "arrow_teleop = rosmaster_x3_slam.arrow_teleop:main",
        ],
    },
)
