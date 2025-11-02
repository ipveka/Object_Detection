"""
Entry point script for running vehicle detection and traffic congestion monitoring.

This script calls the main.py from traffic_detector module.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import and run main
from traffic_detector.main import main

if __name__ == "__main__":
    main()

