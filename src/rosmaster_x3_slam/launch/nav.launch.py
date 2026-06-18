"""
nav.launch.py - bring up Nav2 so you can click goals in RViz.

Because slam_toolbox is already producing the map and the map -> odom transform, we do
NOT need Nav2's map_server or AMCL. So we include nav2_bringup's "navigation_launch.py"
(the navigation half only) and pass it our tuned parameters (config/nav2.yaml).

Run it (after sim + slam) with:  ros2 launch rosmaster_x3_slam nav.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg = get_package_share_directory("rosmaster_x3_slam")
    nav2_bringup = get_package_share_directory("nav2_bringup")

    use_sim_time = LaunchConfiguration("use_sim_time")
    params_file = os.path.join(pkg, "config", "nav2.yaml")

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup, "launch", "navigation_launch.py")
        ),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "params_file": params_file,
        }.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        navigation,
    ])
