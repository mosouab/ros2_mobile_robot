"""
sim.launch.py - start the simulator and put the robot in it.

This brings up four things:
  1. robot_state_publisher - reads the URDF and publishes the robot's fixed TF tree
  2. Gazebo (gz sim)        - the physics + 3D world (our walled room)
  3. a "spawn" step         - drops the robot into that world
  4. ros_gz_bridge          - the translator that shares topics between Gazebo and ROS

Run it with:  ros2 launch rosmaster_x3_slam sim.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    pkg = get_package_share_directory("rosmaster_x3_slam")
    ros_gz_sim = get_package_share_directory("ros_gz_sim")

    # Let the user turn sim-time on/off; it must be ON when using Gazebo.
    use_sim_time = LaunchConfiguration("use_sim_time")
    # headless:=true runs Gazebo with no GUI window (useful on servers / no GPU).
    headless = LaunchConfiguration("headless")

    # File paths inside our package.
    xacro_file = os.path.join(pkg, "urdf", "robot.urdf.xacro")
    world_file = os.path.join(pkg, "worlds", "world.sdf")
    bridge_config = os.path.join(pkg, "config", "ros_gz_bridge.yaml")

    # Turn the .xacro into a plain URDF string (the "robot description").
    robot_description = xacro.process_file(xacro_file).toxml()

    # 1. Publishes the robot's TF tree (base_footprint -> base_link -> wheels/lidar).
    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{
            "robot_description": robot_description,
            "use_sim_time": use_sim_time,
        }],
    )

    # 2. Start Gazebo with our world. "-r" makes it start running immediately.
    #    We declare it twice (GUI vs headless) and only one runs, picked by `headless`.
    gazebo_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": f"-r {world_file}"}.items(),
        condition=UnlessCondition(headless),
    )
    gazebo_headless = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": f"-s -r --headless-rendering {world_file}"}.items(),
        condition=IfCondition(headless),
    )

    # 3. Spawn the robot into Gazebo, reading the URDF from the /robot_description topic.
    #    The name "rosmaster_x3" must match the joint_states topic in ros_gz_bridge.yaml.
    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-topic", "robot_description",
            "-name", "rosmaster_x3",
            "-z", "0.1",          # start a few cm up so it settles onto the floor
        ],
    )

    # 4. The Gazebo <-> ROS bridge, configured from our YAML file.
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        output="screen",
        parameters=[{
            "config_file": bridge_config,
            "use_sim_time": use_sim_time,
        }],
    )

    return LaunchDescription([
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        DeclareLaunchArgument("headless", default_value="false"),
        robot_state_publisher,
        gazebo_gui,
        gazebo_headless,
        spawn_robot,
        bridge,
    ])
