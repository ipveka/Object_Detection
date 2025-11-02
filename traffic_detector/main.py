"""
Main entry point for Vehicle Detection and Traffic Congestion Monitoring.

Processes video files to detect vehicles, count crossings, and monitor congestion.
"""

import cv2
import pandas as pd
import numpy as np
import sys
import os
from pathlib import Path
from typing import List, Dict, Any

# Add parent directory to path for imports when running as script
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import load_config, ensure_output_dir, calculate_time_from_frame
from detector import VehicleDetector
from counter import VehicleCounter
from visualizer import Visualizer


def print_progress(frame_number: int, total_frames: int, count: int, 
                  vehicles_per_min: float, congestion: str):
    """
    Print progress information to console.
    
    Args:
        frame_number: Current frame number
        total_frames: Total number of frames
        count: Current vehicle count
        vehicles_per_min: Vehicles per minute
        congestion: Congestion level
    """
    progress = (frame_number / total_frames) * 100 if total_frames > 0 else 0
    print(f"\rFrame: {frame_number}/{total_frames} ({progress:.1f}%) | "
          f"Count: {count} | Vehicles/min: {vehicles_per_min:.1f} | "
          f"Congestion: {congestion}", end='', flush=True)


def main():
    """Main execution function."""
    print("=" * 60)
    print("Vehicle Detection and Traffic Congestion Monitoring")
    print("=" * 60)
    
    # Load configuration
    # Config is now in project root, utils.load_config will find it automatically
    try:
        config = load_config()
        print(f"\nConfiguration loaded successfully.")
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please ensure config.yaml exists in the project root directory.")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading configuration: {e}")
        sys.exit(1)
    
    # Extract configuration parameters
    video_path = config.get('video_path', 'videos/sample_traffic.mp4')
    line_position = config.get('line_position', [100, 400, 800, 400])
    model_path = config.get('model', 'yolov8n.pt')
    confidence = config.get('confidence', 0.3)
    vehicle_classes = config.get('vehicle_classes', [2, 3, 5, 7])
    time_window = config.get('time_window', 60)
    
    # Check if video file exists
    video_path_obj = Path(video_path)
    if not video_path_obj.exists():
        print(f"\nError: Video file not found: {video_path}")
        print("Please update the 'video_path' in config.yaml with a valid video file.")
        print("\nYou can:")
        print("  1. Download a sample video from UA-DETRAC: https://detrac-db.rit.albany.edu/")
        print("  2. Use any traffic video from YouTube or your own recordings")
        sys.exit(1)
    
    # Ensure output directory exists
    ensure_output_dir()
    
    # Initialize components
    print("\nInitializing components...")
    detector = VehicleDetector(model_path=model_path, confidence=confidence, 
                              vehicle_classes=vehicle_classes)
    print(f"  - Vehicle detector loaded (model: {model_path})")
    
    counter = VehicleCounter(line_position=line_position)
    print(f"  - Vehicle counter initialized (line: {line_position})")
    
    visualizer = Visualizer()
    print("  - Visualizer initialized")
    
    # Open video file
    print(f"\nOpening video: {video_path}")
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video file: {video_path}")
        sys.exit(1)
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = config.get('fps', 30)  # Use config FPS if video FPS is invalid
        print(f"Warning: Could not read video FPS. Using default: {fps}")
    else:
        print(f"Video FPS: {fps}")
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"Video resolution: {width}x{height}")
    print(f"Total frames: {total_frames}")
    
    # Setup video writer for output
    output_video_path = "output/annotated.mp4"
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
    print(f"Output video will be saved to: {output_video_path}")
    
    # Metrics storage
    metrics = []
    
    print("\nProcessing video...")
    print("-" * 60)
    
    frame_number = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            frame_number += 1
            
            # Calculate current time
            current_time = calculate_time_from_frame(frame_number, fps)
            
            # Detect vehicles
            detections = detector.detect(frame)
            
            # Update tracks and check for line crossings
            counter.update_tracks(detections, frame_number, current_time)
            
            # Get current metrics
            vehicle_count = counter.get_count()
            vehicles_per_min = counter.get_vehicles_per_minute(current_time, time_window)
            congestion_level = counter.get_congestion_level(vehicles_per_min)
            
            # Draw annotations
            annotated_frame = visualizer.draw_all(
                frame.copy(),
                detections,
                line_position,
                vehicle_count,
                vehicles_per_min,
                congestion_level
            )
            
            # Write frame to output video
            out.write(annotated_frame)
            
            # Store metrics
            metrics.append({
                'frame': frame_number,
                'timestamp': current_time,
                'vehicles_counted': vehicle_count,
                'vehicles_per_min': vehicles_per_min,
                'congestion_level': congestion_level
            })
            
            # Print progress
            print_progress(frame_number, total_frames, vehicle_count, 
                          vehicles_per_min, congestion_level)
            
            # Display frame (optional, can be commented out for headless operation)
            # cv2.imshow('Traffic Monitoring', annotated_frame)
            # if cv2.waitKey(1) & 0xFF == ord('q'):
            #     break
    
    except KeyboardInterrupt:
        print("\n\nProcessing interrupted by user.")
    except Exception as e:
        print(f"\n\nError during processing: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        cap.release()
        out.release()
        cv2.destroyAllWindows()
    
    print("\n" + "-" * 60)
    print("Processing complete!")
    
    # Save metrics to CSV
    if metrics:
        df = pd.DataFrame(metrics)
        output_csv = "output/metrics.csv"
        df.to_csv(output_csv, index=False)
        print(f"\nMetrics saved to: {output_csv}")
        print(f"Total vehicles counted: {counter.get_count()}")
        
        # Print summary statistics
        print("\nSummary Statistics:")
        print(f"  - Total frames processed: {len(metrics)}")
        print(f"  - Average vehicles/min: {df['vehicles_per_min'].mean():.2f}")
        print(f"  - Peak vehicles/min: {df['vehicles_per_min'].max():.2f}")
        print(f"  - Final congestion level: {metrics[-1]['congestion_level']}")
    else:
        print("No metrics collected (video might be empty or processing failed).")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()

