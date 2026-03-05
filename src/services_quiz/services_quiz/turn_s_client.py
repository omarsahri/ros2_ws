import rclpy
from rclpy.node import Node
from services_quiz_srv.srv import Turn

class TurnRobotClient(Node):
    def __init__(self, node_name = 'turn_robot_client'):
        self.node_name = node_name
        super().__init__(self.node_name)
        service_name = '/turn'
        self.client = self.create_client(Turn,service_name)
        while not self.client.wait_for_service(timeout_sec = 1.0):
            self.get_logger().info('Service '+service_name+' not available. Trying again ...')
        
        self.req = Turn.Request()

    def send_request(self):
        self.future = self.client.call_async(self.req)


def main(args=None):
    rclpy.init(args = args)
    client =  TurnRobotClient()
    # initiate values
    client.req.direction = 'right'
    client.req.angular_velocity = 0.2
    client.req.time = 10.0

    client.send_request()
    while rclpy.ok():
        rclpy.spin_once(client)
        if client.future.done() :
            try:
                response = client.future.result()
            except:
                client.future.result(f'service call failed {e}')
            else:
                client.get_logger().info(str(response))
            break
    
    client.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()