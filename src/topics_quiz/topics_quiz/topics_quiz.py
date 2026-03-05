#!/usr/bin/env python

import rclpy
import time
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.qos import ReliabilityPolicy, QoSProfile
import math
import tf_transformations

class AutonomousExplorationNode(Node):
    def __init__(self):
        super().__init__('topics_quiz_node')

        # Subscriber to LaserScan
        self.subscriber_laser = self.create_subscription(
            LaserScan,
            '/laser_scan',
            self.laserscan_callback,
            QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        )
        self.subscriber_laser
        # Subscriber to Odometry
        self.subscriber_odom = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        )
        self.subscriber_odom
        # Publisher for movement commands
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)


        self.status_publisher_ = self.create_publisher(String, '/nasa_mission', 10)

        self.status_subscription = self.create_subscription(String, '/nasa_mission',self.status_callback ,10)
        self.status_subscription

        # Initialize state variables
        self.turning = False
        self.turn_direction = -0.5  # Default to turning right
        self.distance_from_origin = 0.0
        self.returning_to_origin = False
        self.current_position = {'x': 0.0, 'y': 0.0}  # Store the current x and y position
        self.yaw = 0.0  # Yaw angle of the robot

        self.goal_tolerance = 0.1
        self.home_position = {'x': 0.0, 'y': 0.0}
        self.pickup_position = {'x': -2.342, 'y': -2.432}
        self.current_goal = None
        self.mission_active = False

        self.odom_received = False

        self.get_logger().info("Autonomous Exploration Node Ready...")


    def status_callback(self,msg): 

        self.status = msg.data
        print(self.status)

        if self.status =='Go-Home':
            self.current_goal = self.home_position
            self.mission_active = True
            self.get_logger().info("Going to Home Position")
        elif self.status == 'Go-Pickup':
            self.current_goal = self.pickup_position
            self.mission_active = True
            self.get_logger().info("Going to Pickup Position")
        
        

    def laserscan_callback(self, msg):
        
        if not self.mission_active:
            self.stop_robot()
            return
                

        self.action = Twist()

        # Define the sectors
        sectors = {
            "Right_Rear": (0, 33),
            "Right": (34, 66),
            "Front_Right": (67, 100),
            "Front_Left": (101, 133),
            "Left": (134, 166),
            "Left_Rear": (167, 199)
        }

        # Initialize the minimum distances for each sector
        min_distances = {key: float('inf') for key in sectors.keys()}

        # Find the minimum distance in each sector
        for sector, (start_idx, end_idx) in sectors.items():
            # Ensure the index range is within bounds and not empty
            if start_idx < len(msg.ranges) and end_idx < len(msg.ranges):
                sector_ranges = msg.ranges[start_idx:end_idx + 1]
                if sector_ranges:
                    min_distances[sector] = min(sector_ranges)

        # Define the threshold for obstacle detection
        obstacle_threshold = 0.5  # meters

        # Determine detected obstacles
        detections = {sector: min_distance < obstacle_threshold for sector, min_distance in min_distances.items()}

        # Determine suggested action based on detection
        
        # If obstacles are detected in both front sectors, continue turning
        if detections["Front_Left"] :
            if not self.turning:
                # Start turning if not already turning
                self.turning = True
                self.turn_direction = -0.5  # Turning right
            self.action.angular.z = self.turn_direction  # Continue turning
            self.get_logger().info('Obstacle ahead, turning to clear path.')
        elif detections["Front_Right"] :
            if not self.turning:
                # Start turning if not already turning
                self.turning = True
                self.turn_direction = 0.5  # Turning left
            self.action.angular.z = self.turn_direction  # Continue turning
            self.get_logger().info('Obstacle ahead, turning to clear path.')
        else:
            self.turning = False  # Stop turning when the front is clear
            # Priority 2: Side detections
            if detections["Left"]:
                self.action.linear.x = 0.2  # Move forward slowly
                self.action.angular.z = -0.3  # Slight right turn
                self.get_logger().info('Obstacle on the left, turning slightly right.')
            elif detections["Right"]:
                self.action.linear.x = 0.2  # Move forward slowly
                self.action.angular.z = 0.3  # Slight left turn
                self.get_logger().info('Obstacle on the right, turning slightly left.')
            # Priority 3: Rear detections
            elif detections["Right_Rear"]:
                self.action.linear.x = 0.3  # Move forward
                self.get_logger().info('Obstacle on the right rear, moving forward.')
            elif detections["Left_Rear"]:
                self.action.linear.x = 0.3  # Move forward
                self.get_logger().info('Obstacle on the left rear, moving forward.')
            else:

                self.return_to_origin()
                #self.action.linear.x = 0.5  # Move forward
                self.get_logger().info('No obstacles, moving forward.')

        # Publish the action command
        self.publisher_.publish(self.action)

    def odom_callback(self, msg):
        
        if not self.odom_received:
            self.get_logger().info("Received first odometry message.")
            self.odom_received = True

        # Update the current position and yaw from odometry
        self.current_position['x'] = msg.pose.pose.position.x
        self.current_position['y'] = msg.pose.pose.position.y

        orientation_q = msg.pose.pose.orientation
        orientation_list = [orientation_q.x, orientation_q.y, orientation_q.z, orientation_q.w]
        (roll, pitch, self.yaw) = tf_transformations.euler_from_quaternion(orientation_list)

        # Check if the goal has been reached
        if self.current_goal:
            distance_to_goal = math.sqrt(
                (self.current_position['x'] - self.current_goal['x'])**2 +
                (self.current_position['y'] - self.current_goal['y'])**2
            )
            if distance_to_goal < self.goal_tolerance:
                self.stop_robot()
                self.mission_active = False
                self.current_goal = None
                self.get_logger().info("Goal reached. Robot stopped.")
                self.status_publisher_.publish(String(data='goal-reached'))


    def stop_robot(self):

        stop_msg = Twist()
        self.publisher_.publish(stop_msg)
        #self.get_logger().info('Publishing stop message before shutdown')

    def return_to_origin(self):
        self.action = Twist()
 
        # Calculate the desired angle to the origin
        if self.current_goal == self.pickup_position:
            desired_yaw = math.atan2(self.pickup_position['y']-self.current_position['y'],self.pickup_position['x'] -self.current_position['x'])

        elif self.current_goal == self.home_position:
            desired_yaw = math.atan2(self.home_position['y']-self.current_position['y'],self.home_position['x'] -self.current_position['x'])

        # Calculate the difference between current yaw and desired yaw
        yaw_error = desired_yaw - self.yaw

        # Normalize the yaw error to the range [-pi, pi]
        yaw_error = (yaw_error + math.pi) % (2 * math.pi) - math.pi

        # If the yaw error is significant, rotate towards the origin
        if abs(yaw_error) > 0.2:  # 0.1 radians threshold for orientation
            self.action.angular.z = 0.5 if yaw_error > 0 else -0.5
            self.get_logger().info(f'Turning towards {self.current_goal}. Yaw error: {yaw_error:.2f}')
        else:
            # If oriented towards the origin, move forward
            self.action.linear.x = 0.5
            self.get_logger().info(f'Heading towards {self.current_goal}.')

        # Publish the action command
        self.publisher_.publish(self.action)

    def is_at_position(self, target_position):
        """Check if the robot is within the tolerance of a target position."""
        distance_to_target = math.sqrt(
            (self.current_position['x'] - target_position['x'])**2 +
            (self.current_position['y'] - target_position['y'])**2
        )
        return distance_to_target < self.goal_tolerance



def main(args=None):
    rclpy.init(args=args)
    node = AutonomousExplorationNode()
    
    timeout = time.time() + 5  # wait up to 5 seconds
    while not node.odom_received and time.time() < timeout:
        rclpy.spin_once(node, timeout_sec=0.1)


    # Detect the robot's initial position and decide where to move
    rclpy.spin_once(node)
    print("Node is at home position :",node.is_at_position(node.home_position))
    print("Node is at pickup position :",node.is_at_position(node.pickup_position))
    if not node.is_at_position(node.home_position) and not node.is_at_position(node.pickup_position):
        node.get_logger().info("Initial position not at home or pickup. Moving to home position.")
        node.current_goal = node.home_position
        node.mission_active = True
    print("Mission Active: ",node.mission_active)
    print("Current Goal :",node.current_goal)
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()