"""
Utility functions for the traffic detection system.
Handles configuration loading, directory management, and helper functions.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to the configuration file (if None, tries default locations)
        
    Returns:
        Dictionary containing configuration parameters
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If config file is invalid
    """
    if config_path is None:
        # Try default locations (check project root first)
        project_root = Path(__file__).parent.parent
        possible_paths = [
            project_root / "config.yaml",  # Main project root (preferred)
            Path("config.yaml"),  # Current directory
            Path(__file__).parent / "config.yaml",  # traffic_detector directory
        ]
        for path in possible_paths:
            if path.exists():
                config_path = str(path)
                break
        else:
            # Default to project root
            config_path = str(project_root / "config.yaml")
    
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    return config


def ensure_output_dir(output_dir: str = "output") -> None:
    """
    Create output directory if it doesn't exist.
    
    Args:
        output_dir: Path to output directory
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)


def get_vehicle_classes() -> Dict[str, int]:
    """
    Map vehicle class names to YOLO class IDs.
    
    YOLO class IDs for vehicles:
    - car: 2
    - motorcycle: 3
    - bus: 5
    - truck: 7
    
    Returns:
        Dictionary mapping class names to class IDs
    """
    return {
        'car': 2,
        'motorcycle': 3,
        'bus': 5,
        'truck': 7
    }


def get_class_name(class_id: int) -> str:
    """
    Get class name from YOLO class ID.
    
    Args:
        class_id: YOLO class ID
        
    Returns:
        Class name as string
    """
    class_names = {
        2: 'car',
        3: 'motorcycle',
        5: 'bus',
        7: 'truck'
    }
    return class_names.get(class_id, 'vehicle')


def calculate_time_from_frame(frame_number: int, fps: float) -> float:
    """
    Calculate timestamp from frame number.
    
    Args:
        frame_number: Current frame number (0-indexed)
        fps: Frames per second of the video
        
    Returns:
        Time in seconds
    """
    return frame_number / fps if fps > 0 else 0.0

