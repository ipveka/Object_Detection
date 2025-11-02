# Class Documentation

This document provides detailed documentation for all classes in the Vehicle Detection and Traffic Congestion Monitoring system.

## Table of Contents

- [VehicleDetector](#vehicledetector)
- [VehicleCounter](#vehiclecounter)
- [VehicleTrack](#vehicletrack)
- [Visualizer](#visualizer)

---

## VehicleDetector

**Location:** `traffic_detector/detector.py`

**Description:**  
The `VehicleDetector` class is responsible for detecting vehicles in video frames using the YOLOv8 object detection model. It filters detections to only include vehicle classes (cars, trucks, buses, motorcycles) and returns structured detection information.

### Methods

#### `__init__(model_path="yolov8n.pt", confidence=0.3, vehicle_classes=None)`

Initializes the vehicle detector with a YOLOv8 model.

**Parameters:**
- `model_path` (str): Path to YOLOv8 model file. Default is "yolov8n.pt" (nano model). Other options include:
  - `yolov8s.pt` - Small
  - `yolov8m.pt` - Medium
  - `yolov8l.pt` - Large
  - `yolov8x.pt` - Extra Large (most accurate, slowest)
- `confidence` (float): Minimum confidence threshold for detections (0.0-1.0). Default is 0.3.
- `vehicle_classes` (List[int], optional): List of YOLO class IDs to detect. If None, defaults to [2, 3, 5, 7] which correspond to:
  - 2: car
  - 3: motorcycle
  - 5: bus
  - 7: truck

**Example:**
```python
detector = VehicleDetector(
    model_path="yolov8m.pt",
    confidence=0.25,
    vehicle_classes=[2, 3, 5, 7]
)
```

#### `detect(frame)`

Detects vehicles in a single video frame.

**Parameters:**
- `frame` (numpy.ndarray): Input frame in BGR format (OpenCV standard)

**Returns:**
- `List[Dict[str, Any]]`: List of detection dictionaries, each containing:
  - `'bbox'`: `[x1, y1, x2, y2]` bounding box coordinates
  - `'confidence'`: Detection confidence score (float)
  - `'class_id'`: YOLO class ID (int)
  - `'class_name'`: Vehicle class name (str, e.g., "car", "truck")

**Example:**
```python
detections = detector.detect(frame)
for detection in detections:
    print(f"Found {detection['class_name']} with confidence {detection['confidence']:.2f}")
```

#### `get_center(bbox)`

Calculates the center point of a bounding box.

**Parameters:**
- `bbox` (List[float]): Bounding box coordinates `[x1, y1, x2, y2]`

**Returns:**
- `Tuple[float, float]`: Center coordinates `(x, y)`

**Example:**
```python
center = detector.get_center([100, 200, 300, 400])
# Returns: (200.0, 300.0)
```

---

## VehicleCounter

**Location:** `traffic_detector/counter.py`

**Description:**  
The `VehicleCounter` class tracks vehicles across frames and counts them when they cross a user-defined detection line. It also calculates traffic congestion levels based on vehicles per minute.

### Methods

#### `__init__(line_position, max_disappeared=5, max_distance=50.0)`

Initializes the vehicle counter with a detection line.

**Parameters:**
- `line_position` (List[float]): `[x1, y1, x2, y2]` coordinates defining the detection line. Vehicles crossing this line will be counted.
- `max_disappeared` (int): Maximum number of frames a track can be missing before removal. Default is 5.
- `max_distance` (float): Maximum distance (in pixels) to associate a new detection with an existing track. Default is 50.0.

**Example:**
```python
counter = VehicleCounter(
    line_position=[100, 400, 800, 400],  # Horizontal line across frame
    max_disappeared=10,
    max_distance=75.0
)
```

#### `update_tracks(detections, frame_number, current_time)`

Updates vehicle tracks and checks for line crossings.

**Parameters:**
- `detections` (List[Dict[str, Any]]): List of detection dictionaries from VehicleDetector
- `frame_number` (int): Current frame number
- `current_time` (float): Current time in seconds from video start

**Returns:** None (modifies internal state)

**Behavior:**
- Associates new detections with existing tracks based on centroid distance
- Creates new tracks for unassigned detections
- Checks if vehicles have crossed the detection line
- Removes tracks that haven't been seen for too long

**Example:**
```python
detections = detector.detect(frame)
counter.update_tracks(detections, frame_number=42, current_time=1.4)
```

#### `get_count()`

Returns the total number of vehicles that have crossed the detection line.

**Returns:**
- `int`: Total vehicle count

**Example:**
```python
total_count = counter.get_count()
print(f"Total vehicles counted: {total_count}")
```

#### `get_vehicles_per_minute(current_time, time_window=60.0)`

Calculates vehicles per minute over a sliding time window.

**Parameters:**
- `current_time` (float): Current time in seconds from video start
- `time_window` (float): Time window in seconds. Default is 60.0 (1 minute).

**Returns:**
- `float`: Vehicles per minute calculated over the time window

**Example:**
```python
vehicles_per_min = counter.get_vehicles_per_minute(current_time=120.5, time_window=60.0)
print(f"Current traffic rate: {vehicles_per_min:.1f} vehicles/min")
```

#### `get_congestion_level(vehicles_per_min)`

Determines congestion level based on vehicles per minute.

**Parameters:**
- `vehicles_per_min` (float): Vehicles per minute value

**Returns:**
- `str`: Congestion level - one of:
  - `"Low"`: < 10 vehicles/min
  - `"Medium"`: 10-30 vehicles/min
  - `"High"`: > 30 vehicles/min

**Example:**
```python
vehicles_per_min = counter.get_vehicles_per_minute(current_time)
congestion = counter.get_congestion_level(vehicles_per_min)
print(f"Congestion level: {congestion}")
```

---

## VehicleTrack

**Location:** `traffic_detector/counter.py`

**Description:**  
The `VehicleTrack` class represents a single tracked vehicle across multiple frames. It maintains the vehicle's position history and crossing status.

### Attributes

- `track_id` (int): Unique identifier for this track
- `bbox` (List[float]): Current bounding box `[x1, y1, x2, y2]`
- `frame_number` (int): Frame number when track was created
- `last_seen` (int): Frame number when track was last updated
- `history` (List[Tuple[float, float]]): List of center point coordinates `(x, y)` over time
- `crossed` (bool): Whether the vehicle has crossed the detection line
- `side_before` (str): Which side of the line the vehicle was on previously ("left" or "right")

### Methods

#### `__init__(track_id, bbox, frame_number)`

Initializes a new vehicle track.

**Parameters:**
- `track_id` (int): Unique identifier for this track
- `bbox` (List[float]): Initial bounding box `[x1, y1, x2, y2]`
- `frame_number` (int): Frame number when track was created

#### `update(bbox, frame_number)`

Updates the track with new detection information.

**Parameters:**
- `bbox` (List[float]): New bounding box coordinates
- `frame_number` (int): Current frame number

---

## Visualizer

**Location:** `traffic_detector/visualizer.py`

**Description:**  
The `Visualizer` class handles all visualization and annotation tasks for drawing on video frames. It provides methods for drawing bounding boxes, detection lines, counters, and congestion status.

### Methods

#### `__init__()`

Initializes the visualizer with default colors and settings.

**Color Scheme:**
- Cars: Green (0, 255, 0)
- Trucks: Blue (255, 0, 0)
- Buses: Red (0, 0, 255)
- Motorcycles: Cyan (255, 255, 0)
- Detection line: Orange (0, 165, 255)
- Text: White on black background

#### `draw_detections(frame, detections)`

Draws bounding boxes and labels for detected vehicles.

**Parameters:**
- `frame` (numpy.ndarray): Input frame in BGR format
- `detections` (List[Dict[str, Any]]): List of detection dictionaries

**Returns:**
- `numpy.ndarray`: Annotated frame with bounding boxes and labels

**Example:**
```python
annotated = visualizer.draw_detections(frame, detections)
```

#### `draw_line(frame, line_coords, thickness=3)`

Draws the detection line on the frame.

**Parameters:**
- `frame` (numpy.ndarray): Input frame in BGR format
- `line_coords` (List[float]): `[x1, y1, x2, y2]` line coordinates
- `thickness` (int): Line thickness in pixels. Default is 3.

**Returns:**
- `numpy.ndarray`: Frame with detection line drawn

**Example:**
```python
annotated = visualizer.draw_line(frame, [100, 400, 800, 400])
```

#### `draw_counter(frame, count, congestion_level)`

Draws vehicle count and congestion status on the frame.

**Parameters:**
- `frame` (numpy.ndarray): Input frame in BGR format
- `count` (int): Total vehicle count
- `congestion_level` (str): Congestion level ("Low", "Medium", or "High")

**Returns:**
- `numpy.ndarray`: Frame with counter and congestion status drawn (top-left corner)

**Example:**
```python
annotated = visualizer.draw_counter(frame, count=45, congestion_level="Medium")
```

#### `draw_stats(frame, vehicles_per_min, congestion_level)`

Draws detailed statistics on the frame.

**Parameters:**
- `frame` (numpy.ndarray): Input frame in BGR format
- `vehicles_per_min` (float): Current vehicles per minute
- `congestion_level` (str): Congestion level

**Returns:**
- `numpy.ndarray`: Frame with statistics drawn (top-right corner)

**Example:**
```python
annotated = visualizer.draw_stats(frame, vehicles_per_min=22.5, congestion_level="Medium")
```

#### `draw_all(frame, detections, line_coords, count, vehicles_per_min, congestion_level)`

Convenience method to draw all annotations on a single frame.

**Parameters:**
- `frame` (numpy.ndarray): Input frame in BGR format
- `detections` (List[Dict[str, Any]]): List of detection dictionaries
- `line_coords` (List[float]): Detection line coordinates
- `count` (int): Total vehicle count
- `vehicles_per_min` (float): Current vehicles per minute
- `congestion_level` (str): Congestion level

**Returns:**
- `numpy.ndarray`: Fully annotated frame

**Example:**
```python
annotated = visualizer.draw_all(
    frame,
    detections,
    line_position,
    vehicle_count,
    vehicles_per_min,
    congestion_level
)
```

---

## Usage Examples

### Basic Detection and Counting

```python
from traffic_detector.detector import VehicleDetector
from traffic_detector.counter import VehicleCounter
from traffic_detector.visualizer import Visualizer

# Initialize components
detector = VehicleDetector(model_path="yolov8n.pt", confidence=0.3)
counter = VehicleCounter(line_position=[100, 400, 800, 400])
visualizer = Visualizer()

# Process a frame
detections = detector.detect(frame)
counter.update_tracks(detections, frame_number=1, current_time=0.033)

# Get metrics
count = counter.get_count()
vehicles_per_min = counter.get_vehicles_per_minute(current_time=0.033)
congestion = counter.get_congestion_level(vehicles_per_min)

# Visualize
annotated = visualizer.draw_all(
    frame, detections, [100, 400, 800, 400],
    count, vehicles_per_min, congestion
)
```

---

## Notes

- All coordinates are in pixel space, with origin (0, 0) at top-left corner
- Bounding boxes use format `[x1, y1, x2, y2]` where (x1, y1) is top-left and (x2, y2) is bottom-right
- Frame format is BGR (Blue-Green-Red) as used by OpenCV
- Time is measured in seconds from video start
- Frame numbers are 1-indexed (first frame is frame 1)

