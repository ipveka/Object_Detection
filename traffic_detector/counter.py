"""
Vehicle counting and congestion monitoring module.
Tracks vehicles and detects line crossings for counting.
"""

import numpy as np
from typing import List, Dict, Tuple, Any
from collections import deque
import time


class VehicleTrack:
    """Represents a tracked vehicle across frames."""
    
    def __init__(self, track_id: int, bbox: List[float], frame_number: int):
        """
        Initialize a vehicle track.
        
        Args:
            track_id: Unique identifier for this track
            bbox: Initial bounding box [x1, y1, x2, y2]
            frame_number: Frame number when track was created
        """
        self.track_id = track_id
        self.bbox = bbox
        self.frame_number = frame_number
        self.last_seen = frame_number
        self.history = [(bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2]  # Center points
        self.crossed = False
        self.side_before = None  # Which side of the line the vehicle was on
    
    def update(self, bbox: List[float], frame_number: int):
        """Update track with new detection."""
        self.bbox = bbox
        self.last_seen = frame_number
        center_x = (bbox[0] + bbox[2]) / 2
        center_y = (bbox[1] + bbox[3]) / 2
        self.history.append((center_x, center_y))


class VehicleCounter:
    """
    Counts vehicles crossing a detection line and calculates congestion levels.
    """
    
    def __init__(self, line_position: List[float], max_disappeared: int = 5,
                 max_distance: float = 50.0):
        """
        Initialize the vehicle counter.
        
        Args:
            line_position: [x1, y1, x2, y2] coordinates for detection line
            max_disappeared: Max frames a track can be missing before removal
            max_distance: Max distance to associate detection with existing track
        """
        self.line_position = line_position
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance
        
        self.tracks: List[VehicleTrack] = []
        self.next_id = 0
        self.total_count = 0
        
        # Time window for congestion calculation
        self.crossing_times = deque()  # Store timestamps when vehicles cross
        
        # Line endpoints for easier calculation
        self.line_start = np.array([line_position[0], line_position[1]])
        self.line_end = np.array([line_position[2], line_position[3]])
    
    def _point_to_line_distance(self, point: np.ndarray) -> float:
        """
        Calculate perpendicular distance from point to line.
        
        Args:
            point: [x, y] point coordinates
            
        Returns:
            Distance to line
        """
        line_vec = self.line_end - self.line_start
        point_vec = point - self.line_start
        
        line_len_sq = np.dot(line_vec, line_vec)
        if line_len_sq == 0:
            return np.linalg.norm(point - self.line_start)
        
        t = max(0, min(1, np.dot(point_vec, line_vec) / line_len_sq))
        projection = self.line_start + t * line_vec
        return np.linalg.norm(point - projection)
    
    def _which_side_of_line(self, point: np.ndarray) -> str:
        """
        Determine which side of the line a point is on.
        
        Args:
            point: [x, y] point coordinates
            
        Returns:
            'left' or 'right' based on line orientation
        """
        # Using cross product to determine side
        line_vec = self.line_end - self.line_start
        point_vec = point - self.line_start
        cross = np.cross(line_vec, point_vec)
        
        # Return 'right' for positive cross, 'left' for negative
        return 'right' if cross > 0 else 'left'
    
    def _calculate_center(self, bbox: List[float]) -> Tuple[float, float]:
        """Calculate center point of bounding box."""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)
    
    def _associate_detection_to_track(self, detections: List[Dict[str, Any]]) -> List[int]:
        """
        Associate detections to existing tracks using centroid distance.
        
        Args:
            detections: List of detection dictionaries
            
        Returns:
            List of track indices for each detection (None if no match)
        """
        if len(self.tracks) == 0:
            return [None] * len(detections)
        
        # Calculate distances between detection centers and track centers
        detection_centers = [self._calculate_center(d['bbox']) for d in detections]
        track_centers = [self._calculate_center(t.bbox) for t in self.tracks]
        
        # Create distance matrix
        distances = np.zeros((len(detections), len(self.tracks)))
        for i, det_center in enumerate(detection_centers):
            for j, track_center in enumerate(track_centers):
                dist = np.sqrt((det_center[0] - track_center[0])**2 + 
                              (det_center[1] - track_center[1])**2)
                distances[i, j] = dist
        
        # Simple greedy assignment
        assigned = [None] * len(detections)
        used_tracks = set()
        
        # Sort by distance and assign
        assignments = []
        for i in range(len(detections)):
            for j in range(len(self.tracks)):
                if distances[i, j] < self.max_distance and j not in used_tracks:
                    assignments.append((i, j, distances[i, j]))
        
        assignments.sort(key=lambda x: x[2])  # Sort by distance
        
        for det_idx, track_idx, dist in assignments:
            if assigned[det_idx] is None and track_idx not in used_tracks:
                assigned[det_idx] = track_idx
                used_tracks.add(track_idx)
        
        return assigned
    
    def update_tracks(self, detections: List[Dict[str, Any]], frame_number: int, 
                     current_time: float):
        """
        Update vehicle tracks and check for line crossings.
        
        Args:
            detections: List of detection dictionaries
            frame_number: Current frame number
            current_time: Current time in seconds
        """
        # Associate detections to tracks
        assignments = self._associate_detection_to_track(detections)
        
        # Update existing tracks
        used_tracks = set()
        for det_idx, track_idx in enumerate(assignments):
            if track_idx is not None:
                track = self.tracks[track_idx]
                track.update(detections[det_idx]['bbox'], frame_number)
                used_tracks.add(track_idx)
                
                # Check for line crossing
                center = self._calculate_center(track.bbox)
                center_point = np.array(center)
                
                current_side = self._which_side_of_line(center_point)
                
                # Check if vehicle crossed the line
                if track.side_before is not None and track.side_before != current_side:
                    # Vehicle crossed the line
                    if not track.crossed:
                        track.crossed = True
                        self.total_count += 1
                        self.crossing_times.append(current_time)
                        
                track.side_before = current_side
        
        # Create new tracks for unassigned detections
        for det_idx, track_idx in enumerate(assignments):
            if track_idx is None:
                new_track = VehicleTrack(self.next_id, detections[det_idx]['bbox'], frame_number)
                center = self._calculate_center(detections[det_idx]['bbox'])
                center_point = np.array(center)
                new_track.side_before = self._which_side_of_line(center_point)
                self.tracks.append(new_track)
                self.next_id += 1
        
        # Remove old tracks that haven't been seen
        self.tracks = [t for t in self.tracks 
                      if (frame_number - t.last_seen <= self.max_disappeared) 
                      or t in [self.tracks[idx] for idx in used_tracks if idx < len(self.tracks)]]
    
    def get_count(self) -> int:
        """Get total number of vehicles that have crossed the line."""
        return self.total_count
    
    def get_vehicles_per_minute(self, current_time: float, time_window: float = 60.0) -> float:
        """
        Calculate vehicles per minute over the specified time window.
        
        Args:
            current_time: Current time in seconds
            time_window: Time window in seconds (default: 60 for 1 minute)
            
        Returns:
            Vehicles per minute
        """
        # Remove crossings outside the time window
        cutoff_time = current_time - time_window
        while len(self.crossing_times) > 0 and self.crossing_times[0] < cutoff_time:
            self.crossing_times.popleft()
        
        # Calculate vehicles in the window
        vehicles_in_window = len(self.crossing_times)
        
        # Convert to vehicles per minute
        vehicles_per_minute = (vehicles_in_window / time_window) * 60.0
        
        return vehicles_per_minute
    
    def get_congestion_level(self, vehicles_per_min: float) -> str:
        """
        Determine congestion level based on vehicles per minute.
        
        Args:
            vehicles_per_min: Vehicles per minute
            
        Returns:
            Congestion level: 'Low', 'Medium', or 'High'
        """
        if vehicles_per_min < 10:
            return "Low"
        elif vehicles_per_min <= 30:
            return "Medium"
        else:
            return "High"

