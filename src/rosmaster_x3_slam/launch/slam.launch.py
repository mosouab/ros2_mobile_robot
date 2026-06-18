"""
slam.launch.py - run slam_toolbox to build a map, and open RViz to watch it.

slam_toolbox already ships a launch file for "online async" mapping; we just hand it
our settings file (config/slam_toolbox.yaml). It subscribes to /scan and the odom TF,
and publishes the map plus the map -> odom transform.

We also start RViz here, preloaded with our config (rviz/slam.rviz). That config sets
the RViz "Fixed Frame" to `map`, which is important: if the fixed frame is a
robot-attached frame instead (like base_link), RViz pins the robot in place and the
whole map appears to spin around it whenever the robot turns. Starting RViz from here
means you always get the correct fixed frame. Pass rviz:=false to skip it.

Run it (after sim.launch.py) with:  ros2 launch rosmaster_x3_slam slam.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("rosmaster_x3_slam")
    slam_toolbox = get_package_share_directory("slam_toolbox")

    use_sim_time = LaunchConfiguration("use_sim_time")
    use_rviz = LaunchConfiguration("rviz")
    params_file = os.path.join(pkg, "config", "slam_toolbox.yaml")
    rviz_config = os.path.join(pkg, "rviz", "slam.rviz")

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(slam_toolbox, "launch", "online_async_launch.py")
        ),
        launch_arguments={
            "slam_params_file": params_file,
            "use_sim_time": use_sim_time,
        }.items(),
    )

    # RViz, preloaded with our config (Fixed Frame = map).
    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", rviz_config],
        parameters=[{"use_sim_time": use_sim_time}],
        output="screen",
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="true"),
        slam,
        rviz,
    ])
