import rclpy
from rclpy.node import Node
from cv_bridge import CvBridge
from sensor_msgs.msg import Image
from mars_rover_tasks.text_recog import TextRecognition as TextRecognitionModel
from custom_interfaces.srv import TextRecognition


class TextRecognitionCustomNode(Node):
    def __init__(self,node_name = 'text_recognition_custom_server_node'):
        self.node_name = node_name
        super().__init__(self.node_name)
        
        east_model_path = '/home/user/ros2_ws/src/basic_ros2_extra_files/text_detector/frozen_east_text_detection.pb'
        min_confidence = 0.5
        width = 320
        height = 320
        padding = 0.0

        self.text_recognizer = TextRecognitionModel(east_model_path, min_confidence, width, height, padding)
        self.bridge = CvBridge()


        self.subscription = self.create_subscription(
                            Image,
                            '/leo/camera/image_raw',
                            self.image_callback,
                            1)

        name_service = '/text_recognition_custom_service'
        self.srv = self.create_service(TextRecognition, name_service, self.get_status_callback)
        
        # Variable to store the last detected text and bounding box
        self.last_detected_text = ''
        self.last_bounding_box = (0, 0, 0, 0)  # start_x, start_y, end_x, end_y


        self.get_logger().info(name_service+" Service Server Ready...")



    def image_callback(self,msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        # Perform text recognition
        results = self.text_recognizer.recognize_text(cv_image)
        # Print or log the results

        if results:
            for (start_x, start_y, end_x, end_y), text in results:
                cleaned_text = text.rstrip(".\n\x0c")
                self.last_detected_text = cleaned_text
                self.last_bounding_box = (start_x, start_y, end_x, end_y)
                break  # Only keep the first recognized text
                # You can also publish or process the recognized text further
        else: 
            self.last_detected_text = ''
            self.last_bounding_box = (0, 0, 0, 0)

        self.get_logger().info(f'Result: {self.last_detected_text}')

    def get_status_callback(self, request, response):
        # Respond with success = True if the detected text is "FOOD" or "WASTE"
        detected_text = self.last_detected_text.upper()
        requested_text = request.label.upper()

        if detected_text == requested_text:
            response.success = True
            response.start_x, response.start_y, response.end_x, response.end_y = self.last_bounding_box
        else:
            response.success = False
            response.start_x = response.start_y = response.end_x = response.end_y = 0

        # Always return the detected text in the message element
        response.message = detected_text if detected_text else 'No text detected'

        self.get_logger().info(f'Service called. Requested label: {request.label}, Detected text: {detected_text}, Success: {response.success}')
        return response


def main(args=None):

    rclpy.init(args=args)
    node = TextRecognitionCustomNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()