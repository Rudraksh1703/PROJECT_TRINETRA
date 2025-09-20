"""
Object Detection Module for Trinetra 2.0
Detects objects in camera feed and provides detailed information about detected objects
"""

import cv2
import numpy as np
import time
from typing import List, Dict, Tuple, Optional

class ObjectDetector:
    def __init__(self):
        """Initialize YOLO object detection model"""
        self.net = None
        self.output_layers = None
        self.classes = []
        self.colors = []
        self.confidence_threshold = 0.5
        self.nms_threshold = 0.4
        self.model_loaded = False
        
        # Try to load YOLO model
        self.load_yolo_model()
    
    def load_yolo_model(self):
        """Load YOLO model for object detection"""
        try:
            # COCO class names
            self.classes = [
                "person", "bicycle", "car", "motorbike", "aeroplane", "bus", "train", "truck",
                "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench",
                "bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra",
                "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
                "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
                "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
                "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
                "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "sofa",
                "pottedplant", "bed", "diningtable", "toilet", "tvmonitor", "laptop", "mouse",
                "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
                "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier",
                "toothbrush"
            ]
            
            # Generate random colors for each class
            self.colors = np.random.uniform(0, 255, size=(len(self.classes), 3))
            
            # Try to load pre-trained YOLO weights (if available)
            # For now, we'll use OpenCV's built-in object detection capabilities
            print("Object detection initialized with OpenCV built-in capabilities")
            self.model_loaded = True
            
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            print("Using fallback object detection methods")
            self.model_loaded = False
    
    def detect_objects_simple(self, frame: np.ndarray) -> Dict:
        """Simple object detection using OpenCV built-in methods"""
        try:
            # Convert to grayscale for processing
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Use Haar cascades for basic object detection
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
            
            # Detect faces
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            eyes = eye_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Basic contour detection for objects
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edges = cv2.Canny(blurred, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter significant contours
            significant_contours = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:  # Only consider larger objects
                    significant_contours.append(contour)
            
            # Prepare results
            detected_objects = []
            object_counts = {}
            
            # Add faces
            for (x, y, w, h) in faces:
                detected_objects.append({
                    'class': 'person',
                    'confidence': 0.8,
                    'bbox': [x, y, w, h],
                    'center': (x + w//2, y + h//2)
                })
                object_counts['person'] = object_counts.get('person', 0) + 1
            
            # Add general objects based on contours
            for i, contour in enumerate(significant_contours[:10]):  # Limit to top 10
                x, y, w, h = cv2.boundingRect(contour)
                area = cv2.contourArea(contour)
                
                # Classify based on shape and size
                object_type = self.classify_contour(contour, area)
                
                detected_objects.append({
                    'class': object_type,
                    'confidence': 0.6,
                    'bbox': [x, y, w, h],
                    'center': (x + w//2, y + h//2)
                })
                object_counts[object_type] = object_counts.get(object_type, 0) + 1
            
            return {
                'objects': detected_objects,
                'counts': object_counts,
                'total_objects': len(detected_objects),
                'detection_method': 'opencv_simple'
            }
            
        except Exception as e:
            print(f"Error in simple object detection: {e}")
            return {
                'objects': [],
                'counts': {},
                'total_objects': 0,
                'detection_method': 'error'
            }
    
    def classify_contour(self, contour, area):
        """Classify contour based on shape characteristics"""
        # Calculate shape properties
        perimeter = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
        
        # Classify based on number of vertices and area
        vertices = len(approx)
        
        if vertices == 3:
            return "triangular_object"
        elif vertices == 4:
            # Check if it's square-like or rectangular
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = float(w) / h
            if 0.8 <= aspect_ratio <= 1.2:
                if area > 5000:
                    return "table"
                else:
                    return "book"
            else:
                if area > 10000:
                    return "furniture"
                else:
                    return "rectangular_object"
        elif vertices > 10:
            # Circular objects
            if area > 3000:
                return "circular_object"
            else:
                return "small_round_object"
        else:
            # General classification based on size
            if area > 15000:
                return "large_object"
            elif area > 5000:
                return "medium_object"
            else:
                return "small_object"
    
    def detect_objects(self, frame: np.ndarray) -> Dict:
        """Main object detection function"""
        if not self.model_loaded:
            return self.detect_objects_simple(frame)
        
        try:
            # For now, use simple detection
            # In future, can be enhanced with YOLO or other advanced models
            return self.detect_objects_simple(frame)
            
        except Exception as e:
            print(f"Error in object detection: {e}")
            return {
                'objects': [],
                'counts': {},
                'total_objects': 0,
                'detection_method': 'error'
            }
    
    def draw_detections(self, frame: np.ndarray, detections: Dict) -> np.ndarray:
        """Draw bounding boxes and labels on frame"""
        try:
            annotated_frame = frame.copy()
            
            for obj in detections['objects']:
                x, y, w, h = obj['bbox']
                class_name = obj['class']
                confidence = obj['confidence']
                
                # Choose color based on class
                color_idx = hash(class_name) % len(self.colors) if self.colors else 0
                color = self.colors[color_idx] if self.colors else (0, 255, 0)
                color = tuple(map(int, color))
                
                # Draw bounding box
                cv2.rectangle(annotated_frame, (x, y), (x + w, y + h), color, 2)
                
                # Draw label
                label = f"{class_name}: {confidence:.2f}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
                cv2.rectangle(annotated_frame, (x, y - label_size[1] - 10), 
                            (x + label_size[0], y), color, -1)
                cv2.putText(annotated_frame, label, (x, y - 5), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            
            # Add summary text
            summary = f"Objects: {detections['total_objects']}"
            cv2.putText(annotated_frame, summary, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            return annotated_frame
            
        except Exception as e:
            print(f"Error drawing detections: {e}")
            return frame
    
    def get_detection_summary(self, detections: Dict) -> str:
        """Generate human-readable summary of detections"""
        try:
            if detections['total_objects'] == 0:
                return "No objects detected in the frame."
            
            summary_parts = []
            summary_parts.append(f"Total objects detected: {detections['total_objects']}")
            
            # List object counts
            if detections['counts']:
                summary_parts.append("Object breakdown:")
                for obj_type, count in detections['counts'].items():
                    plural = "s" if count > 1 else ""
                    summary_parts.append(f"  - {count} {obj_type}{plural}")
            
            return "\n".join(summary_parts)
            
        except Exception as e:
            print(f"Error generating detection summary: {e}")
            return "Error generating object detection summary."

# Global object detector instance
object_detector = ObjectDetector()

def detect_objects_in_frame(frame):
    """Convenience function for object detection"""
    return object_detector.detect_objects(frame)

def draw_object_detections(frame, detections):
    """Convenience function for drawing detections"""
    return object_detector.draw_detections(frame, detections)

def get_object_summary(detections):
    """Convenience function for getting detection summary"""
    return object_detector.get_detection_summary(detections)
