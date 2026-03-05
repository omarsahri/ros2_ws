import rclpy
from rclpy.node import Node
from services_quiz_srv.srv import Turn
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from rclpy.qos import ReliabilityPolicy, QoSProfile


class TurnRobotServer(Node):
    def __init__(self,node_name = 'turn_robot_server'):
        self.node_name = node_name
        super().__init__(self.node_name)

        self.subscriber = self.create_subscription(LaserScan,'/laser_scan', self.laserscan_callback,QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE))

        self.publisher_ = self.create_publisher(Twist, '/cmd_vel',10)
        self.vel_msg = Twist()

        name_service = '/turn'
        self.srv = self.create_service(Turn, name_service, self.turn_robot_callback)

        self.timer = None
        self.service_response = None
        self.current_request = None

        self.get_logger().info("Service Server is Ready ...")

    def turn_robot_callback(self, request, response):
        
        
        self.current_request = request
        self.service_response = response

        if request.direction.lower() == 'left':
            self.vel_msg.angular.z = abs(request.angular_velocity)
        elif request.direction.lower() == 'right':
            self.vel_msg.angular.z = - abs(request.angular_velocity)
        else:
            self.get_logger().error(f'Invalid direction: {request.direction}')
            response.success = False
            return response

        self.publisher_.publish(self.vel_msg)
        self.get_logger().info(f"Spinning {request.direction} at {request.angular_velocity} rad/s for {request.time} seconds")
        self.timer = self.create_timer(request.time, self.stop_spin)


        import time
        time.sleep(request.time)

        response.success = True
        return response


    def stop_spin(self):
        # Stop robot
        self.vel_msg.angular.z = 0.0
        self.publisher_.publish(self.vel_msg)

        # Respond
        #self.get_logger().info("Spin complete, robot stopped.")
        #if self.service_response:
        #    self.service_response.success = True

        # Cleanup
        if self.timer:
            self.timer.cancel()
            self.timer = None
        self.service_response = None
        self.current_request = None

    def laserscan_callback(self,msg):
        pass

def main(args=None):
    rclpy.init(args=args)
    node = TurnRobotServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()