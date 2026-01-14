from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    ld = LaunchDescription()

    turtlesim_node = Node(
        package="turtlesim",
        executable="turtlesim_node",
    )
    
    turtle_spawner_node = Node(
        package="turtle_master",
        executable="turtle_spawner",
    )
    
    turtle_catcher_node = Node(
        package = "turtle_master",
        executable = "turtle_catcher",
    )    
    
    
    ld.add_action(turtlesim_node)
    ld.add_action(turtle_spawner_node)
    ld.add_action(turtle_catcher_node)

    return ld
