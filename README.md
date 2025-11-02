# Vehicle Detection and Traffic Congestion Monitoring

A complete Python project for detecting vehicles in video feeds, counting vehicles crossing a detection line, and monitoring traffic congestion levels in real-time.

## Features

- **Vehicle Detection**: Uses YOLOv8 to detect cars, trucks, buses, and motorcycles
- **Line Crossing Detection**: Tracks vehicles and counts when they cross a user-defined line
- **Congestion Monitoring**: Calculates traffic congestion based on vehicles per minute:
  - **Low**: < 10 vehicles/min
  - **Medium**: 10-30 vehicles/min
  - **High**: > 30 vehicles/min
- **Visual Annotations**: Real-time visualization with bounding boxes, counters, and congestion indicators
- **Metrics Export**: Saves frame-by-frame metrics to CSV file
- **Video Output**: Generates annotated video with all detections and statistics

## Project Structure

```
Object_Detection/
├── src/
│   └── run_detection.py      # Entry point script (calls traffic_detector/main.py)
├── traffic_detector/
│   ├── __init__.py
│   ├── main.py              # Main processing logic
│   ├── detector.py          # YOLOv8 vehicle detection logic
│   ├── counter.py           # Vehicle counting and line crossing detection
│   ├── visualizer.py        # Drawing annotations, boxes, counts, congestion labels
│   └── utils.py             # Helper functions, config loading
├── docs/
│   ├── classes.md           # Detailed class documentation
│   └── data_sources.md      # Information about video data sources
├── notebooks/
│   └── traffic_detection_demo.ipynb  # Step-by-step interactive tutorial
├── output/
│   ├── annotated.mp4        # Output video with annotations
│   └── metrics.csv          # Frame-by-frame metrics
├── config.yaml              # Configuration file (project root)
├── requirements.txt         # Python dependencies (project root)
└── README.md                # This file
```

## Requirements

- Python 3.10 or higher
- CUDA-capable GPU (optional, but recommended for faster processing)

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd Object_Detection
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   This will install:
   - `ultralytics` (YOLOv8)
   - `opencv-python` (video processing)
   - `numpy` (numerical operations)
   - `pandas` (data handling)
   - `matplotlib` (plotting)
   - `pyyaml` (configuration)

3. **Download YOLOv8 model** (automatically downloaded on first run):
   The model file (`yolov8n.pt` by default) will be automatically downloaded from Ultralytics on first use.

## Configuration

Edit `config.yaml` in the project root to customize settings:

```yaml
# Path to input video file
video_path: "videos/sample_traffic.mp4"

# Detection line coordinates [x1, y1, x2, y2]
# Vehicles crossing this line will be counted
line_position: [100, 400, 800, 400]

# YOLOv8 model to use
# Options: yolov8n.pt (nano, fastest), yolov8s.pt, yolov8m.pt, yolov8l.pt, yolov8x.pt (most accurate)
model: "yolov8n.pt"

# Minimum confidence threshold for detections (0.0 - 1.0)
confidence: 0.3

# Vehicle classes to detect (YOLO class IDs)
# 2 = car, 3 = motorcycle, 5 = bus, 7 = truck
vehicle_classes: [2, 3, 5, 7]

# Time window in seconds for congestion calculation
time_window: 60
```

### Key Configuration Parameters

- **video_path**: Path to your input video file (relative or absolute)
- **line_position**: `[x1, y1, x2, y2]` coordinates defining the detection line. Vehicles crossing this line are counted.
- **model**: YOLOv8 model size (nano is fastest, xlarge is most accurate)
- **confidence**: Detection confidence threshold (lower = more detections, higher = fewer but more accurate)
- **time_window**: Time window in seconds for calculating vehicles per minute (default: 60 seconds = 1 minute)

## Usage

1. **Prepare your video:**
   - Place your video file in the specified location (or update `video_path` in config.yaml)
   - Ensure the video shows traffic from a clear angle (aerial or side view works best)

2. **Run the detection system:**
   ```bash
   python src/run_detection.py
   ```
   
   Alternatively, you can run the module directly:
   ```bash
   python -m traffic_detector.main
   ```

3. **Monitor progress:**
   The system will display real-time progress including:
   - Current frame number
   - Total vehicles counted
   - Vehicles per minute
   - Current congestion level

4. **Check outputs:**
   - `output/annotated.mp4`: Video with all annotations and statistics
   - `output/metrics.csv`: Frame-by-frame metrics (frame number, timestamp, counts, congestion)

## Interactive Tutorial

For a step-by-step interactive tutorial, open the Jupyter notebook:
```bash
jupyter notebook notebooks/traffic_detection_demo.ipynb
```

This notebook demonstrates each component of the system interactively, allowing you to:
- Understand how each component works
- Experiment with parameters
- Visualize intermediate results
- Debug issues step by step

## How Congestion Levels Are Calculated

The system uses a **sliding time window** approach:

1. **Vehicle Counting**: Each time a vehicle crosses the detection line, it's recorded with a timestamp.

2. **Time Window Filtering**: Only vehicles that crossed within the last N seconds (default: 60 seconds) are considered.

3. **Vehicles per Minute Calculation**: 
   ```
   vehicles_per_minute = (vehicles_in_window / time_window_seconds) * 60
   ```

4. **Congestion Classification**:
   - **Low**: < 10 vehicles/min (light traffic)
   - **Medium**: 10-30 vehicles/min (moderate traffic)
   - **High**: > 30 vehicles/min (heavy traffic/congestion)

The congestion level updates in real-time as vehicles cross the line, providing a dynamic view of traffic conditions.

## Using Your Own Video

To use your own traffic video:

1. **Obtain a traffic video:**
   - Record your own (from a safe location!)
   - Download from public sources:
     - **UA-DETRAC Dataset**: https://detrac-db.rit.albany.edu/
     - **Kaggle Traffic Datasets**: Various traffic video datasets
     - **YouTube**: Search for "traffic jam", "highway traffic", "intersection camera"

2. **Place the video file** in your project directory (or any accessible path)

3. **Update `config.yaml`** (in project root):
   ```yaml
   video_path: "path/to/your/video.mp4"
   ```

4. **Adjust the detection line**:
   - Open your video in a video player to note coordinates
   - Update `line_position: [x1, y1, x2, y2]` in config.yaml
   - The line should be positioned where you want to count vehicles (e.g., across a lane)

5. **Run the system** as described above

### Tips for Best Results

- **Camera Angle**: Overhead or side views work best. Avoid extreme angles.
- **Video Quality**: Higher resolution videos provide better detection accuracy
- **Lighting**: Well-lit videos perform better than dark/overexposed footage
- **Line Position**: Place the detection line perpendicular to traffic flow for accurate counting
- **Model Selection**: Use `yolov8n.pt` for speed or `yolov8m.pt`/`yolov8l.pt` for better accuracy on distant/small vehicles

## Output Files

### annotated.mp4
Video file with:
- Bounding boxes around detected vehicles (color-coded by type)
- Detection line (orange line)
- Vehicle count and congestion status (top-left)
- Vehicles per minute (top-right)

### metrics.csv
CSV file with columns:
- `frame`: Frame number
- `timestamp`: Time in seconds from video start
- `vehicles_counted`: Total vehicles counted up to this frame
- `vehicles_per_min`: Current vehicles per minute
- `congestion_level`: Current congestion level (Low/Medium/High)

## Troubleshooting

### Video file not found
- Ensure the `video_path` in config.yaml is correct
- Use absolute paths if relative paths don't work
- Check that the file exists and is readable

### Low detection accuracy
- Try lowering the `confidence` threshold (e.g., 0.25)
- Use a larger model (`yolov8m.pt` or `yolov8l.pt`)
- Ensure good video quality and lighting

### Vehicles not being counted
- Check that `line_position` coordinates are correct for your video
- Ensure the line crosses the path of vehicles
- Try adjusting the line position to be more perpendicular to traffic flow

### Performance issues
- Use `yolov8n.pt` (nano model) for faster processing
- Reduce video resolution if needed
- Process shorter video segments

## Example Output

```
============================================================
Vehicle Detection and Traffic Congestion Monitoring
============================================================

Configuration loaded successfully.

Initializing components...
  - Vehicle detector loaded (model: yolov8n.pt)
  - Vehicle counter initialized (line: [100, 400, 800, 400])
  - Visualizer initialized

Opening video: videos/sample_traffic.mp4
Video FPS: 30.0
Video resolution: 1920x1080
Total frames: 1800
Output video will be saved to: output/annotated.mp4

Processing video...
------------------------------------------------------------
Frame: 1800/1800 (100.0%) | Count: 45 | Vehicles/min: 22.5 | Congestion: Medium
------------------------------------------------------------
Processing complete!

Metrics saved to: output/metrics.csv
Total vehicles counted: 45

Summary Statistics:
  - Total frames processed: 1800
  - Average vehicles/min: 22.3
  - Peak vehicles/min: 35.2
  - Final congestion level: Medium
============================================================
```

## License

See LICENSE file for details.

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## Documentation

Additional documentation is available in the `docs/` folder:

- **`docs/classes.md`**: Detailed documentation for all classes (VehicleDetector, VehicleCounter, Visualizer, etc.)
- **`docs/data_sources.md`**: Comprehensive guide on where to obtain traffic videos for testing

## Acknowledgments

- **YOLOv8** by Ultralytics for state-of-the-art object detection
- **OpenCV** for video processing capabilities
- **UA-DETRAC** dataset for providing quality traffic video data for testing
