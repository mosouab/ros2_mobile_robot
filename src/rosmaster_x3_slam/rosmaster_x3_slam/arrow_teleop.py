"""
arrow_teleop - drive the robot with just the arrow keys.

  Up arrow     -> drive forward
  Down arrow   -> drive backward
  Left arrow   -> turn left  (rotate in place)
  Right arrow  -> turn right (rotate in place)
  Space        -> stop
  q  (or Ctrl-C) -> quit

Unlike teleop_twist_keyboard, there are no separate speed keys and no holonomic
on/off toggle - just the arrows. The robot keeps moving at a fixed speed until you
press another arrow or Space. Tweak the two speed numbers below to taste.

Run it (while the sim is up) with:  ros2 run rosmaster_x3_slam arrow_teleop
"""

import os
import sys
import select
import termios
import tty

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# How fast the robot goes. Lower these if it feels too quick.
LINEAR_SPEED = 0.3   # metres per second (forward / backward)
ANGULAR_SPEED = 1.0  # radians per second (turning)

# What the terminal sends when you press each arrow key.
ARROW_UP = "\x1b[A"
ARROW_DOWN = "\x1b[B"
ARROW_RIGHT = "\x1b[C"
ARROW_LEFT = "\x1b[D"

INSTRUCTIONS = """
Drive with the ARROW KEYS:
   Up / Down    = forward / backward
   Left / Right = turn left / right
   Space        = stop
   q            = quit
"""


def read_key(settings):
    """Read one keypress without waiting for Enter. Returns '' if nothing was pressed."""
    fd = sys.stdin.fileno()
    tty.setraw(fd)
    key = ""
    # Wait up to 0.1s for a key, so the loop keeps publishing even when idle.
    if select.select([sys.stdin], [], [], 0.1)[0]:
        # Read straight from the file descriptor (up to 3 bytes) so an arrow key's
        # 3-byte escape sequence (e.g. ESC [ A) arrives whole, in one read.
        key = os.read(fd, 3).decode(errors="ignore")
    # Put the terminal back to normal so printed text looks right.
    termios.tcsetattr(fd, termios.TCSADRAIN, settings)
    return key


def main():
    rclpy.init()
    node = Node("arrow_teleop")
    publisher = node.create_publisher(Twist, "cmd_vel", 10)

    settings = termios.tcgetattr(sys.stdin)
    twist = Twist()
    print(INSTRUCTIONS)

    try:
        while rclpy.ok():
            key = read_key(settings)

            if key == ARROW_UP:
                twist.linear.x, twist.angular.z = LINEAR_SPEED, 0.0
            elif key == ARROW_DOWN:
                twist.linear.x, twist.angular.z = -LINEAR_SPEED, 0.0
            elif key == ARROW_LEFT:
                twist.linear.x, twist.angular.z = 0.0, ANGULAR_SPEED
            elif key == ARROW_RIGHT:
                twist.linear.x, twist.angular.z = 0.0, -ANGULAR_SPEED
            elif key == " ":
                twist.linear.x, twist.angular.z = 0.0, 0.0
            elif key == "q" or key == "\x03":  # q or Ctrl-C
                break
            # Any other key: keep the current command (robot keeps moving).

            publisher.publish(twist)
    finally:
        # Always send a stop command on the way out so the robot doesn't run off.
        publisher.publish(Twist())
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
