"""
Vehicle detection module using YOLOv8.
Handles object detection and filtering for vehicles.
"""

import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Dict, Any


class VehicleDetector:
    """
    Vehicle detector using YOLOv8 model.
    Detects vehicles (cars, trucks, buses, motorcycles) in video frames.
    """
    
    def __init__(self, model_path: str = "yolov8n.pt", confidence: float = 0.3, 
                 vehicle_classes: List[int] = None):
        """
        Initialize the vehicle detector.
        
        Args:
            model_path: Path to YOLOv8 model file
            confidence: Minimum confidence threshold for detections
            vehicle_classes: List of YOLO class IDs to detect (default: vehicle classes)
        """
        self.model = YOLO(model_path)
        self.confidence = confidence
        
        # Default vehicle classes: car(2), motorcycle(3), bus(5), truck(7)
        if vehicle_classes is None:
            self.vehicle_classes = [2, 3, 5, 7]
        else:
            self.vehicle_classes = vehicle_classes
    
    def detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect vehicles in a single frame.
        
        Args:
            frame: Input frame as numpy array (BGR format)
            
        Returns:
            List of detections, each containing:
            - 'bbox': [x1, y1, x2, y2] bounding box coordinates
            - 'confidence': Detection confidence score
            - 'class_id': YOLO class ID
            - 'class_name': Vehicle class name
        """
        # Run YOLO detection
        results = self.model(frame, conf=self.confidence, verbose=False)
        
        detections = []
        
        if len(results) > 0:
            boxes = results[0].boxes
            
            for i in range(len(boxes)):
                class_id = int(boxes.cls[i])
                
                # Filter for vehicle classes only
                if class_id in self.vehicle_classes:
                    bbox = boxes.xyxy[i].cpu().numpy()
                    confidence = float(boxes.conf[i].cpu().numpy())
                    
                    detection = {
                        'bbox': bbox.tolist(),  # [x1, y1, x2, y2]
                        'confidence': confidence,
                        'class_id': class_id,
                        'class_name': self.model.names[class_id]
                    }
                    detections.append(detection)
        
        return detections
    
    def get_center(self, bbox: List[float]) -> Tuple[float, float]:
        """
        Calculate center point of a bounding box.
        
        Args:
            bbox: [x1, y1, x2, y2] bounding box coordinates
            
        Returns:
            (x, y) center coordinates
        """
        x1, y1, x2, y2 = bbox
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        return (center_x, center_y)

