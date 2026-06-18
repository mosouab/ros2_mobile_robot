# ROS 2 Mobile Robot — SLAM in simulation

A small project where a wheeled robot drives around a room in Gazebo and builds a
map of it as it goes. It runs on ROS 2 Jazzy. You steer the robot with the arrow
keys, watch the map fill in, and once there's enough of a map you can click a goal
and let it drive there on its own.

The robot is a Yahboom ROSMASTER X3. The whole thing is kept small on purpose — just
launch files, a couple of config files, and one short Python node. No C++.

![Gazebo on the left, the map being built in RViz on the right](docs/screenshot.png)

## What's inside

- a Gazebo world (a simple walled room)
- the X3 robot with a 2D lidar
- slam_toolbox doing the mapping
- Nav2 for navigation
- a small keyboard node so you can drive with the arrow keys

## What you need

Ubuntu 24.04 with ROS 2 Jazzy and Gazebo (Harmonic). Then a few extra packages:

```bash
sudo apt install ros-jazzy-slam-toolbox ros-jazzy-navigation2 ros-jazzy-nav2-bringup ros-jazzy-teleop-twist-keyboard
```

## Build

```bash
cd ros2_mobile_robot
colcon build
source install/setup.bash
```

## Run

Bring up everything (Gazebo, SLAM, Nav2, RViz) with one command:

```bash
ros2 launch rosmaster_x3_slam bringup.launch.py
```

Open a second terminal, source it again, and start driving:

```bash
source install/setup.bash
ros2 run rosmaster_x3_slam arrow_teleop
```

Arrow keys move the robot, space stops it, `q` quits. Drive around and the map grows
as the lidar picks up the walls. To send the robot somewhere by itself, click
"2D Goal Pose" in RViz and pick a spot.

Want to keep the map? Save it:

```bash
ros2 run nav2_map_server map_saver_cli -f my_map
```

If you'd rather start the pieces one at a time, there are separate launch files too:
`sim.launch.py`, `slam.launch.py`, and `nav.launch.py`.

## About the wheels

The real X3 has mecanum wheels. In simulation they caused more problems than they
solved — the wheels would spin without actually moving the robot much, so the
odometry lied and the map drifted whenever the robot turned. So I drive it as a
plain two-wheel (differential) robot instead: the rear wheels are powered and a
caster holds up the front. The front wheels are still on there, just for looks.
With that change the reported motion matches the real motion and the map behaves.

One thing worth knowing: if the map looks like it spins around the robot when you
turn, that's RViz, not the map. Set the Fixed Frame (top-left in RViz) to `map`.

## Credits

The robot model and meshes are adapted from
[automaticaddison/yahboom_rosmaster](https://github.com/automaticaddison/yahboom_rosmaster)
(BSD-3-Clause).
