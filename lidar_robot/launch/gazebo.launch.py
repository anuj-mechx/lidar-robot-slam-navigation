# ROS2 & Gazebo Launch File of the differential drive robot

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node
import xacro

def generate_launch_description():

    #this name has to match the robot name in the Xacro file

    robotXacroName = 'lidar_differential_drive_robot'

    #this is the name of our package, at the same time, this is the name of the
    #folder that will be used to define the paths

    namePackage = 'lidar_robot'

    #this is a relative path to the xacro file defining the model

    modelFileRelativePath = 'model/robot.xacro'

    #if you want to define your own empty world, then you gotta create "empty_world.world" and
    #provide relative path to the Gazebo world file as shown below:
    worldFileRelativePath = 'model/slam_world.sdf'

    #this is the absolute path to the model

    pathModelFile = os.path.join(get_package_share_directory(namePackage),modelFileRelativePath)

    #Absolute path to your custom world file(IF you made it)
    pathWorldFile = os.path.join(get_package_share_directory(namePackage),worldFileRelativePath)

    #get the robot description from the xacro model file
    robotDescription = xacro.process_file(pathModelFile).toxml()

    #this is the launch file from the gazebo_ros package

    gazebo_rosPackageLaunch = PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('ros_gz_sim'),'launch','gz_sim.launch.py'))

    #this is the launch description
    #i.e. if you are using your own world model
    gazeboLaunch = IncludeLaunchDescription(gazebo_rosPackageLaunch, launch_arguments={'gz_args': ['-r -v -v4 ', pathWorldFile], 'on_exit_shutdown': 'true'}.items())

    #if you are using empty world model then:
    #gazeboLaunch = IncludeLaunchDescription(gazebo_rosPackageLaunch, launch_arguments={'gz_args': ['-r -v -v4 empty.sdf'], 'on_exit_shutdown': 'true'}.items())

    #Gazebo node
    spawnModelNodeGazebo = Node (
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', robotXacroName,
            '-topic', 'robot_description'
        ],
        output = 'screen',
    )

    #Robot State Publisher Node

    nodeRobotStatePublisher = Node (
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description' : robotDescription, 'use_sim_time': True}]
    )

    #this is very important -> to control the robot from ROS2
    bridge_params = os.path.join(get_package_share_directory(namePackage),'parameters','bridge_parameters.yaml')

    start_gazebo_ros_bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '--ros-args',
            '-p',
            f'config_file:={bridge_params}',
        ],
        output='screen',
    )

    #here, we create an empty launch description object
    launchDescriptionObject = LaunchDescription()

    #we add gazeboLaunch

    launchDescriptionObject.add_action(gazeboLaunch)

    #we add the three nodes

    launchDescriptionObject.add_action(spawnModelNodeGazebo)
    launchDescriptionObject.add_action(nodeRobotStatePublisher)
    launchDescriptionObject.add_action(start_gazebo_ros_bridge_cmd)

    return launchDescriptionObject



