"""
bringup.launch.py - the one-command demo: simulator + SLAM + Nav2 + RViz.

This includes the other three launch files. RViz is started by slam.launch.py (with
the correct `map` fixed frame), so we don't start it again here.

After running it, open a second terminal and drive the robot with the arrow keys:

    ros2 run rosmaster_x3_slam arrow_teleop

Then watch the map grow in RViz, or click "2D Goal Pose" to send a Nav2 goal.

Run it with:  ros2 launch rosmaster_x3_slam bringup.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg = get_package_share_directory("rosmaster_x3_slam")
    launch_dir = os.path.join(pkg, "launch")

    use_sim_time = LaunchConfiguration("use_sim_time")

    def include(name):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(launch_dir, name)),
            launch_arguments={"use_sim_time": use_sim_time}.items(),
        )

    sim = include("sim.launch.py")
    slam = include("slam.launch.py")   # also starts RViz (Fixed Frame = map)
    nav = include("nav.launch.py")

    # Give Gazebo a few seconds to start before launching SLAM, Nav2, and RViz,
    # so the /scan and TF data they need already exists.
    delayed = TimerAction(period=5.0, actions=[slam, nav])

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        sim,
        delayed,
    ])
