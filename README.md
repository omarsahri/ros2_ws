# ros2_ws_basics

ROS 2 colcon workspace with custom interfaces, action/server clients, services, and Mars rover task packages.

See [LICENSE](LICENSE) for license terms.

## Prerequisites

- [ROS 2](https://docs.ros.org/en/rolling/Installation.html) (install and source your distro, e.g. `source /opt/ros/<distro>/setup.bash`)
- Optional: `leo_description` for the GoToPose action server (if using `my_action_server` with Leo)

## Build

From the repository root:

```bash
colcon build --symlink-install
source install/setup.bash
```

## Packages

| Package | Description |
|---------|-------------|
| `custom_interfaces` | Custom messages, services (e.g. TextRecognition), and actions (GoToPose) |
| `my_action_server` | GoToPose action server |
| `my_action_client` | GoToPose action client (uses custom_interfaces) |
| `mars_rover_tasks` | Mars rover tasks (text recognition, plant detector; uses custom_interfaces) |
| `mars_rover_systems` | Mars rover systems |
| `services_quiz` / `services_quiz_srv` | Service quiz packages |
| `topics_quiz` | Topics quiz |
| `basics_ros2_multithreading` | Multithreading examples |
| `test_pkg` | Test package |
| `basic_ros2_extra_files` | Extra ROS 2 files |

## Run

After building and sourcing, run nodes as usual, e.g.:

```bash
ros2 run my_action_server action_server
ros2 run my_action_client custom_action_client
```
