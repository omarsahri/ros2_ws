import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger

class TextRecognitionClient(Node):
    def __init__(self,node_name = 'text_recognition_client'):
        self.node_name = node_name
        super().__init__(self.node_name)

        service_name = '/text_recognition_service'
        self.client = self.create_client(Trigger, service_name)

        while not self.client.wait_for_service(timeout_sec= 1.0):
            self.get_logger().info('Service'+service_name+' not available, waiting again...')

        self.req = Trigger.Request()

    def send_request(self):

        self.future = self.client.call_async(self.req)


def main(args = None):
    rclpy.init(args = args)
    client = TextRecognitionClient()
    client.send_request()
    while rclpy.ok():
        rclpy.spin_once(client)
        if client.future.done():
            try:
                response = client.future.result()
            
            except Exception as e:
                client.get_logger().info(f'Service call failed: {e}')
            else:
                client.get_logger().info(f'Success: {response.success}')
                client.get_logger().info(f'Detected Text: {response.message}')
            break


if __name__ == '__main__':
    main()