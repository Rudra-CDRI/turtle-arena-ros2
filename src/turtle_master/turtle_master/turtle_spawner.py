#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import random
from turtlesim.srv import Spawn, Kill
from functools import partial

#importing custom interfaces
from turtle_master_interface.srv import CatchTurtle
from turtle_master_interface.msg import Turtle, TurtleArray


class TurtleSpawner(Node): 
    def __init__(self):
        super().__init__("turtle_spawner")
        
        #list of alive turtles
        self.alive_turtles = []
        
        # Broadcasting the list of alive turtles to the catcher
        self.turtle_pub = self.create_publisher(TurtleArray, "alive_turtles", 10 )
        
       #Service server: Handles the request to catch (kill) a turtle
        self.catch_service = self.create_service(CatchTurtle, "catch_turtle", self.handle_catch_turtle) 
        
        # timers
        self.spawn_timer = self.create_timer(random.uniform(1.0, 2.5), self.spawn_timer_callback)
        self.pub_timer = self.create_timer(0.5, self.publish_turtles)
        
        
    def spawn_timer_callback(self):
        self.spawn_new_turtle()
    
    def publish_turtles(self):
        msg = TurtleArray()
        msg.turtles = self.alive_turtles
        self.turtle_pub.publish(msg)
    
    def spawn_new_turtle(self):
        # We need a client to call the spawn service of turtlesim
        client = self.create_client(Spawn, "spawn")
        while not client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Spawn service not available, waiting again...")
            return

        # random coordinates for spawning turtle
        x = random.uniform(1.0, 10.0)
        y = random.uniform(1.0, 10.0)
        theta = random.uniform(0.0, 6.28)  
        name = f"turtle_{random.randint(1000, 9999)}"
        
        request = Spawn.Request()
        request.x = x
        request.y = y
        request.theta = theta
        request.name = name
        
        future = client.call_async(request)
        #pass the data to the callback so that we can add it to the list on success
        
        future.add_done_callback(partial(self.on_spawn_complete, name=name, x=x, y=y))
        
    def on_spawn_complete(self, future, name, x, y):
        try:
            response = future.result()
            self.get_logger().info(f"Service response received for spawning turtle: {name}")
            
            # Create a Turtle obj and add it to the list
            new_turtle = Turtle()
            new_turtle.name = name
            new_turtle.x = x
            new_turtle.y = y
            self.alive_turtles.append(new_turtle)
            
            
        except Exception as e:
            self.get_logger().error(f"Service call failed {e}")
        else:
            self.get_logger().info(f"Spawned new turtle: {response.name} at ({x}, {y})") 
    
    
    def handle_catch_turtle(self, request, response):
        # this metjod is called when the turtle catches says that it has caught a turtle 
        
        turtle_name = request.name
        
        # 1.kill it from the simulation
        self.call_kill_service(turtle_name)
        # 2.remove it from the alive_turtles list
        original_length = len(self.alive_turtles)
        self.alive_turtles = [turtle for turtle in self.alive_turtles if turtle.name != turtle_name]

        if len(self.alive_turtles) < original_length:
            self.get_logger().info(f"{turtle_name} has been caught and removed! ")
            response.success = True
            
        else:
            self.get_logger().info(f"{turtle_name} not found in alive turtles list.")
            response.success = False

        return response
        
    def call_kill_service(self, name):
        client = self.create_client(Kill, "kill")
        while not client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Kill service not available, waiting again...")
            return
        
        request = Kill.Request()
        request.name = name
        
        future = client.call_async(request)
        future.add_done_callback(partial(self.on_kill_complete, name=name))
        
    def on_kill_complete(self, future, name):
        try:
            response = future.result()
        except Exception as e:
            self.get_logger().error(f"Service call failed {e}")
        else:
            self.get_logger().info(f"Killed turtle: {name}")
            
        



def main(args=None):
    rclpy.init(args=args)
    node = TurtleSpawner()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()