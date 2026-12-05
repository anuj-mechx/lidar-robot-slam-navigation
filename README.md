# LiDAR Robot: SLAM & Autonomous Navigation

A custom-designed differential-drive robot simulation built with **ROS 2 Jazzy** and **Gazebo Sim**. The robot uses a simulated LiDAR sensor for mapping and autonomous navigation.

## Project overview

This project brings together a custom robot model, LiDAR sensing, SLAM, and the ROS 2 Navigation stack.

### Main features

- Custom differential-drive robot model created using **URDF/Xacro**
- Robot simulation in **Gazebo Sim**
- Simulated 2D GPU LiDAR publishing laser scan data
- ROS–Gazebo communication using `ros_gz_bridge`
- 2D map generation using **SLAM Toolbox**
- Autonomous navigation using **Nav2**
- Goal selection through RViz2's **2D Goal Pose** tool

### Technologies

- ROS 2 Jazzy
- Gazebo Sim
- URDF / Xacro
- `ros_gz_sim` and `ros_gz_bridge`
- SLAM Toolbox (`slam_toolbox`)
- Navigation2 (`nav2_bringup`)
- RViz2
- Python (ROS 2 package build system: `ament_python`)

## Robot model

<p align="center">
  <img src="assets/robot_model.jpg" width="700" alt="LiDAR Robot Model">
</p>

The robot is a custom differential-drive design described in Xacro. Its model includes:

- Main robot body
- Two driven wheels
- A castor wheel
- LiDAR link and simulated LiDAR sensor
- Differential-drive system plugin for velocity control and odometry

The current Xacro model defines the body using dimensions of approximately **1.0 m × 0.6 m × 0.3 m** and the wheel radius as **0.15 m**. Check `model/robot.xacro` for the actual model parameters.

## Custom Gazebo World

<p align="center">
  <img src="assets/gazebo_world.jpg" width="700" alt="Custom Gazebo World">
</p>

The simulation environment is designed using a custom **Simulation Description Format (SDF)** world file.

The world consists of:
- Four walls enclosing the environment to form a box-shaped room.
- A cube-shaped obstacle placed within the room.
- An additional cuboid-shaped obstacle to introduce variation in the environment geometry.

The obstacles provide a basic environment for testing LiDAR-based mapping, obstacle detection, and autonomous navigation.

The custom world is defined in `model/slam_world.sdf`.

## Repository structure

```text
lidar-robot-slam-navigation/
├── config/
│   ├── nav2_params.yaml
│   └── slam_parameters.yaml
├── launch/
│   └── gazebo.launch.py
├── lidar_robot/
│   └── __init__.py
├── model/
│   ├── robot.gazebo
│   ├── robot.xacro
│   └── slam_world.sdf
├── parameters/
│   └── bridge_parameters.yaml
├── resource/
│   └── lidar_robot
├── test/
├── package.xml
├── setup.cfg
└── setup.py
```

> The repository should contain the ROS 2 package under `src/lidar_robot/` if you are publishing the whole `ws_lidar` workspace. The tree above shows the contents of the package itself.

## Requirements

- Ubuntu with ROS 2 Jazzy installed
- Gazebo Sim compatible with your ROS 2 Jazzy installation
- The ROS 2 packages used by this project:
  - `xacro`
  - `robot_state_publisher`
  - `joint_state_publisher`
  - `ros_gz_sim`
  - `ros_gz_bridge`
  - `slam_toolbox`
  - `nav2_bringup`
  - `rviz2`
  - `teleop_twist_keyboard` (for keyboard teleoperation)

Install any missing packages with:

```bash
sudo apt update
sudo apt install ros-jazzy-xacro ros-jazzy-robot-state-publisher \
  ros-jazzy-joint-state-publisher ros-jazzy-ros-gz \
  ros-jazzy-slam-toolbox ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup ros-jazzy-rviz2 \
  ros-jazzy-teleop-twist-keyboard
```

Package names and availability can vary with the ROS/Gazebo installation. If a package is already installed, `apt` will leave it as-is.

## Build the package

Clone this repository into the `src` directory of a ROS 2 workspace. For example:

```bash
mkdir -p ~/ws_lidar/src
cd ~/ws_lidar/src
git clone https://github.com/YOUR_GITHUB_USERNAME/lidar-robot-slam-navigation.git
```

Build the package from the workspace root:

```bash
cd ~/ws_lidar
source /opt/ros/jazzy/setup.bash
colcon build --packages-select lidar_robot
source install/setup.bash
```

If you open a new terminal, source the ROS 2 and workspace setup files again:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ws_lidar/install/setup.bash
```

## Running the project

The commands below follow the workflow used to run this project. Start each long-running command in its **own terminal**. In every new terminal, source the ROS 2 and workspace setup files first.

### 1. Launch the robot in Gazebo

```bash
ros2 launch lidar_robot gazebo.launch.py
```

This launch file starts the Gazebo world, spawns the robot, starts `robot_state_publisher`, and starts the ROS–Gazebo bridge using the package configuration.

### 2. Start SLAM Toolbox

In a second terminal:

```bash
ros2 launch slam_toolbox online_async_launch.py \
  slam_params_file:=$(ros2 pkg prefix lidar_robot)/share/lidar_robot/config/slam_parameters.yaml \
  use_sim_time:=true
```

### 3. Open RViz2

In another terminal:

```bash
rviz2 --ros-args -p use_sim_time:=true
```

Configure RViz2 to display the LiDAR scan and the map. Set the fixed frame to `map` when the map is being published by SLAM.

### 4. Teleoperate the robot to create a map

In another terminal:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Use the keyboard controls to move the robot around the environment and allow SLAM Toolbox to build the map.

### 5. Save the map

After mapping the environment:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/my_map
```

This creates map files such as:

```text
~/my_map.yaml
~/my_map.pgm
```

The saved map is not automatically part of this Git repository. If you want others to use the same map, copy both files into a repository folder such as `maps/` and update the map path in the localization command below.

### 6. Start localization

With Gazebo running and the saved map available, start Nav2 localization in a new terminal:

```bash
ros2 launch nav2_bringup localization_launch.py \
  map:=$HOME/my_map.yaml \
  use_sim_time:=true \
  params_file:=$(ros2 pkg prefix lidar_robot)/share/lidar_robot/config/nav2_params.yaml
```

In RViz2, use **2D Pose Estimate** to provide the robot's approximate initial pose on the map.

### 7. Start autonomous navigation

In another terminal:

```bash
ros2 launch nav2_bringup navigation_launch.py \
  use_sim_time:=true \
  params_file:=$(ros2 pkg prefix lidar_robot)/share/lidar_robot/config/nav2_params.yaml
```

In RViz2, use **2D Goal Pose** to select a destination. Nav2 plans a path and sends velocity commands to the differential-drive robot.

## Demo videos

### SLAM mapping

<!-- Replace the placeholder below with your SLAM mapping video link. -->
https://github.com/user-attachments/assets/3fc2865a-db66-4849-a149-1064c9b973cb

### Autonomous navigation

<!-- Replace the placeholder below with your autonomous navigation video link. -->
https://github.com/user-attachments/assets/09d14de0-61e8-494f-bf0c-bab853a226c6

## Configuration files

| File | Purpose |
|---|---|
| `config/slam_parameters.yaml` | SLAM Toolbox mapping configuration |
| `config/nav2_params.yaml` | Nav2 localization, planning, control, costmap, and related parameters |
| `parameters/bridge_parameters.yaml` | ROS 2 and Gazebo topic bridge configuration |
| `launch/gazebo.launch.py` | Gazebo world, robot spawn, state publisher, and bridge launch |
| `model/robot.xacro` | Robot structure, links, joints, and dimensions |
| `model/robot.gazebo` | Gazebo-specific plugins, friction, and LiDAR sensor configuration |
| `model/slam_world.sdf` | Gazebo simulation world |

## Notes

- This repository contains the robot package, not the generated `build/`, `install/`, or `log/` workspace directories.
- The map generated during a SLAM session is a separate output. Include the `.yaml` and image map files in the repository only if you want to distribute a sample map.
- The commands assume the package is named `lidar_robot` and the workspace is `ws_lidar`.
- The project has been tested in the author's ROS 2 Jazzy environment. Setup details may need adjustment on other ROS 2 distributions or Gazebo versions.

## License

MIT
