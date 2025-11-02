"""
Visualization module for drawing annotations on video frames.
Handles drawing bounding boxes, detection line, counters, and congestion status.
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Tuple


class Visualizer:
    """
    Handles all visualization tasks for the traffic monitoring system.
    """
    
    def __init__(self):
        """Initialize the visualizer."""
        # Colors for different vehicle types (BGR format)
        self.colors = {
            'car': (0, 255, 0),      # Green
            'truck': (255, 0, 0),    # Blue
            'bus': (0, 0, 255),      # Red
            'motorcycle': (255, 255, 0),  # Cyan
            'vehicle': (128, 128, 128)    # Gray
        }
        
        # Color for detection line
        self.line_color = (0, 165, 255)  # Orange
        
        # Color for text
        self.text_color = (255, 255, 255)  # White
        self.text_bg_color = (0, 0, 0)     # Black
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict[str, Any]]) -> np.ndarray:
        """
        Draw bounding boxes and labels for detected vehicles.
        
        Args:
            frame: Input frame (BGR format)
            detections: List of detection dictionaries
            
        Returns:
            Annotated frame
        """
        for detection in detections:
            bbox = detection['bbox']
            x1, y1, x2, y2 = [int(coord) for coord in bbox]
            confidence = detection['confidence']
            class_name = detection.get('class_name', 'vehicle')
            
            # Get color for this vehicle type
            color = self.colors.get(class_name, self.colors['vehicle'])
            
            # Draw bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label
            label = f"{class_name}: {confidence:.2f}"
            
            # Draw label background
            (label_width, label_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            cv2.rectangle(
                frame, 
                (x1, y1 - label_height - baseline - 5),
                (x1 + label_width, y1),
                color,
                -1
            )
            
            # Draw label text
            cv2.putText(
                frame,
                label,
                (x1, y1 - baseline - 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                self.text_color,
                1
            )
        
        return frame
    
    def draw_line(self, frame: np.ndarray, line_coords: List[float], 
                  thickness: int = 3) -> np.ndarray:
        """
        Draw the detection line.
        
        Args:
            frame: Input frame (BGR format)
            line_coords: [x1, y1, x2, y2] line coordinates
            thickness: Line thickness
            
        Returns:
            Annotated frame
        """
        x1, y1, x2, y2 = [int(coord) for coord in line_coords]
        
        # Draw line
        cv2.line(frame, (x1, y1), (x2, y2), self.line_color, thickness)
        
        # Draw endpoints
        cv2.circle(frame, (x1, y1), 5, self.line_color, -1)
        cv2.circle(frame, (x2, y2), 5, self.line_color, -1)
        
        return frame
    
    def draw_counter(self, frame: np.ndarray, count: int, 
                    congestion_level: str) -> np.ndarray:
        """
        Draw vehicle count and congestion status.
        
        Args:
            frame: Input frame (BGR format)
            count: Total vehicle count
            congestion_level: Congestion level ('Low', 'Medium', 'High')
            
        Returns:
            Annotated frame
        """
        # Congestion level colors
        congestion_colors = {
            'Low': (0, 255, 0),      # Green
            'Medium': (0, 165, 255), # Orange
            'High': (0, 0, 255)      # Red
        }
        
        # Prepare text
        count_text = f"Vehicles: {count}"
        congestion_text = f"Congestion: {congestion_level}"
        
        # Draw count background
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        thickness = 2
        
        (count_w, count_h), _ = cv2.getTextSize(count_text, font, font_scale, thickness)
        (cong_w, cong_h), _ = cv2.getTextSize(congestion_text, font, font_scale, thickness)
        
        padding = 10
        bg_height = count_h + cong_h + padding * 3
        bg_width = max(count_w, cong_w) + padding * 2
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (10 + bg_width, 10 + bg_height), 
                     self.text_bg_color, -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw count text
        cv2.putText(
            frame,
            count_text,
            (10 + padding, 10 + count_h + padding),
            font,
            font_scale,
            self.text_color,
            thickness
        )
        
        # Draw congestion text with color
        congestion_color = congestion_colors.get(congestion_level, self.text_color)
        cv2.putText(
            frame,
            congestion_text,
            (10 + padding, 10 + count_h + cong_h + padding * 2),
            font,
            font_scale,
            congestion_color,
            thickness
        )
        
        return frame
    
    def draw_stats(self, frame: np.ndarray, vehicles_per_min: float, 
                   congestion_level: str) -> np.ndarray:
        """
        Draw detailed statistics on the frame.
        
        Args:
            frame: Input frame (BGR format)
            vehicles_per_min: Current vehicles per minute
            congestion_level: Congestion level
            
        Returns:
            Annotated frame
        """
        stats_text = f"Vehicles/min: {vehicles_per_min:.1f}"
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        
        (text_w, text_h), _ = cv2.getTextSize(stats_text, font, font_scale, thickness)
        
        # Position at top right
        x = frame.shape[1] - text_w - 20
        y = 30
        
        # Draw background
        overlay = frame.copy()
        cv2.rectangle(overlay, (x - 10, y - text_h - 10), 
                     (x + text_w + 10, y + 5), self.text_bg_color, -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        # Draw text
        cv2.putText(
            frame,
            stats_text,
            (x, y),
            font,
            font_scale,
            self.text_color,
            thickness
        )
        
        return frame
    
    def draw_all(self, frame: np.ndarray, detections: List[Dict[str, Any]], 
                line_coords: List[float], count: int, vehicles_per_min: float,
                congestion_level: str) -> np.ndarray:
        """
        Draw all annotations on a single frame.
        
        Args:
            frame: Input frame (BGR format)
            detections: List of detection dictionaries
            line_coords: Detection line coordinates
            count: Total vehicle count
            vehicles_per_min: Vehicles per minute
            congestion_level: Congestion level
            
        Returns:
            Fully annotated frame
        """
        frame = self.draw_line(frame, line_coords)
        frame = self.draw_detections(frame, detections)
        frame = self.draw_counter(frame, count, congestion_level)
        frame = self.draw_stats(frame, vehicles_per_min, congestion_level)
        
        return frame

