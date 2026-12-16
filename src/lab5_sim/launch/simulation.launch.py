import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    package = get_package_share_directory('lab5_sim')
    world = os.path.join(package, 'worlds', 'lab5_world.sdf')
    config = os.path.join(package, 'config', 'bridge.yaml')
    headless = LaunchConfiguration('headless')

    server = ExecuteProcess(
        cmd=['gz', 'sim', '-r', '-s', '-v', '3', world],
        condition=IfCondition(headless),
        output='screen',
    )
    with_gui = ExecuteProcess(
        cmd=['gz', 'sim', '-r', '-v', '3', world],
        condition=UnlessCondition(headless),
        output='screen',
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='gazebo_bridge',
        parameters=[{'config_file': config}],
        output='screen',
    )

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='true'),
        server,
        with_gui,
        bridge,
    ])
