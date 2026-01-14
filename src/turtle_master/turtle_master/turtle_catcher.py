#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from functools import partial
import random
from turtlesim.msg import Pose
import math

# importing custom interfaces
from turtle_master_interface.srv import CatchTurtle
from turtle_master_interface.msg import Turtle, TurtleArray


class TurtleCatcher(Node):
    def __init__(self):
        super().__init__("turtle_catcher")
        
        self.current_pose = None
        self.target_turtle = None # name,x ,y
        self.active_turtles_msg = None
        
    # memory of already caught turtles
        self.caught_turtles = []
        
        self.KP_LINEAR = 2.0
        self.KP_ANGULAR = 6.0
        self.DISTANCE_THRESHOLD = 0.2

        
        # subscribers
        self.pose_sub = self.create_subscription(Pose, "turtle1/pose", self.pose_callback, 10)
        self.turtle_sub = self.create_subscription(TurtleArray, "alive_turtles", self.turtle_callback, 10)
        
        # publishers
        self.vel_pub = self.create_publisher(Twist, "turtle1/cmd_vel", 10)
        
        # client for spawner's catch service
        self.catch_client = self.create_client(CatchTurtle, "catch_turtle")

        self.timer = self.create_timer(0.2, self.control_loop)
    
        
        
    def pose_callback(self, msg):
        self.current_pose = msg
        
    def turtle_callback(self, msg):
        self.active_turtles_msg = msg
        
    def get_nearest_turtle(self):
        if self.active_turtles_msg is None or len(self.active_turtles_msg.turtles) == 0:
            return None
        
        if self.current_pose is None:
            return None
        
        nearest_turtle = None
        min_distance = float('inf')
        
        for turtle in self.active_turtles_msg.turtles:
            
            # filtering out the caught turtles
            if turtle.name in self.caught_turtles:
                continue
            
            dist = math.sqrt((turtle.x - self.current_pose.x)**2 + (turtle.y - self.current_pose.y)**2)
            if dist < min_distance:
                min_distance = dist
                nearest_turtle = turtle

        return nearest_turtle

    def control_loop(self):
        # waiting for pose data
        if self.current_pose is None:
            return
        
        #finding TARGET
        # continually update the target to the nearest turtle
        target = self.get_nearest_turtle()
        
        if target is None:
            self.stop_turtle()
            self.get_logger().info("No turtles to catch...", throttle_duration_sec=2.0)
            
            
            return
        
        self.target_turtle = target
        
        
        
        # calculating distance error
        dx = self.target_turtle.x - self.current_pose.x
        dy = self.target_turtle.y - self.current_pose.y
        dist_error = math.sqrt(dx**2 + dy**2)
             
        # stop condition check
        if dist_error < self.DISTANCE_THRESHOLD:
            self.stop_turtle()
            self.caught_turtles.append(self.target_turtle.name)
            self.get_logger().info(f"Turtle has reached the target position: ({self.current_pose.x ,  self.current_pose.y})")
            self.call_catch_service(self.target_turtle.name)
            self.target_turtle = None
            return
        
        target_angle = math.atan2(dy, dx)
        # angular_error = target_angle - self.current_pose.theta
        # normalized angle ensure that the angle is within -pi to pi
        
        angle_diff = self.normalize_angle(target_angle - self.current_pose.theta)
        

        
        twist = Twist()
        twist.linear.x = self.KP_LINEAR * dist_error
        twist.angular.z = self.KP_ANGULAR * angle_diff
        

        
        self.get_logger().debug(f"Distance Error: {dist_error}, Angular Error: {angle_diff} \nLinear Velocity: {twist.linear.x}, Angular Velocity: {twist.angular.z}")
        
        self.vel_pub.publish(twist)
        
    def call_catch_service(self, turtle_name):
        if not self.catch_client.service_is_ready():
            self.get_logger().info("Catch service not available, waiting...")
            return
        
        request = CatchTurtle.Request()
        request.name = turtle_name
        
        future = self.catch_client.call_async(request)
        future.add_done_callback(partial(self.catch_response_callback, turtle_name=turtle_name))    
        
    def catch_response_callback(self, future, turtle_name):
        try:
            response = future.result()
            if response.success:
                self.get_logger().info(f"Successfully caught turtle: {turtle_name}")
            else:
                self.get_logger().info(f"Failed to catch turtle: {turtle_name}")
        except Exception as e:
            self.get_logger().error(f"Service call failed: {e}")

    def normalize_angle(self, angle):
        while angle > math.pi:
            angle -= 2 * math.pi
        while angle < -math.pi:
            angle += 2 * math.pi
        return angle
    
    def stop_turtle(self):
        stop_msg = Twist()
        stop_msg.linear.x = 0.0
        stop_msg.angular.z = 0.0
        self.vel_pub.publish(stop_msg)
        
        
def main(args=None):
    rclpy.init(args= args)
    node = TurtleCatcher()
    rclpy.spin(node)
    rclpy.shutdown()
    
if __name__ == "__main__":
    main()