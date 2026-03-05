import rclpy 
from rclpy.node import Node
from custom_interfaces.srv import TextRecognition


class TextRecognitionClientCustom(Node):
    def __init__(self,node_name = 'text_recognition_client_custom'):
        self.node_name = node_name
        super().__init__(self.node_name)
        service_name = '/text_recognition_service_custom'
        self.client = self.create_client(TextRecognition,service_name)
        while not self.client.wait_for_service(timeout_sec= 1.0):
            self.get_logger().info('Service'+service_name+' not available. Waiting again..')

        self.req = TextRecognition.Request()

    def send_request(self):
        self.future = self.client.call_async(self.req)


def main(args = None):
    rclpy.init(args = args)
    client = TextRecognitionClientCustom()
    label = 'FOOD'
    client.send_request(label)

    while rclpy.ok():
        rclpy.spin_once(client)

        if client.future.done():
            try:
                client.future.result(f'service call failed {e}')
            except Exception as e:
                client.get_logger().info()
            else:
                client.get_logger().info()
