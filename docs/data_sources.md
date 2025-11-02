# Traffic Video Data Sources

This document provides information about where to obtain traffic videos for testing and training the vehicle detection and congestion monitoring system.

## Academic Datasets

### UA-DETRAC Dataset
**Website:** https://detrac-db.rit.albany.edu/  
**Description:**  
UA-DETRAC (UA-DETection and tRACking) is a large-scale benchmark dataset for vehicle detection and tracking. It contains over 100 real-world traffic videos from stationary cameras.

**Features:**
- 100+ video sequences
- Multiple weather conditions and traffic scenarios
- Manually annotated vehicle bounding boxes
- Various viewpoints (aerial, side, front)
- Different lighting conditions

**Download:** Free registration required, then download via their portal.

**Best For:** Training, testing, and benchmarking vehicle detection systems.

---

### VisDrone Dataset
**Website:** https://github.com/VisDrone/VisDrone-Dataset  
**Description:**  
A large-scale benchmark for vision-based drone (aerial) traffic monitoring. Contains videos captured by drones in various urban environments.

**Features:**
- High-resolution aerial views
- Multiple vehicle types
- Dense traffic scenarios
- Various weather conditions

**Download:** Available on GitHub, requires agreement to terms of use.

---

### BDD100K
**Website:** https://www.bdd100k.com/  
**Description:**  
Berkeley DeepDrive dataset contains 100,000 video sequences for autonomous driving research. Includes various traffic scenarios.

**Features:**
- Large-scale dataset (100K videos)
- Diverse driving scenarios
- Multiple weather and lighting conditions
- Urban and highway traffic

**Download:** Free registration required.

---

## Public Video Platforms

### YouTube
**How to Use:**
1. Search for keywords:
   - "traffic jam aerial view"
   - "highway traffic timelapse"
   - "intersection camera"
   - "traffic monitoring camera"
   - "road traffic surveillance"

2. Download videos using:
   ```bash
   # Install yt-dlp (recommended) or youtube-dl
   pip install yt-dlp
   
   # Download a video
   yt-dlp -f "best[ext=mp4]" "VIDEO_URL" -o "videos/traffic_sample.mp4"
   ```

**Best For:** Quick testing and demonstrations.

**Note:** Ensure you have permission to download and use videos. Respect copyright and terms of service.

---

### Traffic Cameras (Public Streams)
Many cities provide public traffic camera feeds. Examples:
- Department of Transportation websites
- Traffic monitoring websites
- Municipal surveillance systems

**Best For:** Real-time testing if available.

**Note:** Check usage policies before recording and using streams.

---

## Self-Recorded Videos

### Using a Smartphone or Camera
**Tips for Good Results:**
1. **Camera Position:**
   - Overhead view (from a bridge or high building)
   - Side view (from a sidewalk or building)
   - Avoid extreme angles that make vehicles hard to detect

2. **Lighting:**
   - Record during daylight for best results
   - Avoid harsh shadows or overexposure
   - Cloudy days often provide even lighting

3. **Video Settings:**
   - Resolution: 1080p or higher preferred
   - Frame rate: 30 FPS is standard
   - Format: MP4 is recommended

4. **Safety:**
   - Never record while driving
   - Use a mount or tripod
   - Record from safe, legal locations

**Best For:** Custom scenarios, specific locations, personal projects.

---

## Synthetic/Simulated Videos

### Traffic Simulation Software
- **SUMO (Simulation of Urban Mobility):** https://sumo.dlr.de/
  - Open-source traffic simulation
  - Can export video from simulations
  - Good for testing in controlled conditions

### Game Engines
- **Unity/Unreal Engine:**
  - Create synthetic traffic scenes
  - Full control over scenarios
  - Useful for data augmentation

**Best For:** Testing specific scenarios, data augmentation, controlled experiments.

---

## Recommended Workflow

### For Testing the System:
1. **Start with UA-DETRAC:** High quality, professionally annotated
2. **Supplement with YouTube videos:** Quick and diverse
3. **Record your own:** For specific use cases

### For Training Custom Models:
1. **UA-DETRAC:** Primary dataset
2. **BDD100K:** Additional diversity
3. **Self-recorded:** Domain-specific scenarios

---

## Video Preparation Tips

Once you have videos, consider:

1. **Format Conversion:**
   ```bash
   # Convert to MP4 with ffmpeg
   ffmpeg -i input.avi -c:v libx264 -c:a aac output.mp4
   ```

2. **Resolution:**
   - 720p minimum for good detection
   - 1080p or higher preferred
   - Higher resolution = better accuracy but slower processing

3. **Duration:**
   - Start with 30-60 second clips for testing
   - Longer videos for comprehensive analysis
   - Consider splitting very long videos

4. **FPS (Frames Per Second):**
   - 24-30 FPS is standard
   - Higher FPS = smoother but larger files
   - Lower FPS = faster processing but less smooth tracking

---

## Legal and Ethical Considerations

1. **Copyright:** Ensure you have rights to use downloaded videos
2. **Privacy:** Be mindful of privacy when recording public spaces
3. **Terms of Service:** Check platform policies before downloading
4. **Licensing:** Verify dataset licenses for academic/commercial use

---

## Quick Start Example

1. **Get a sample video:**
   ```bash
   mkdir videos
   # Download from UA-DETRAC or YouTube
   ```

2. **Update config.yaml:**
   ```yaml
   video_path: "videos/my_traffic_video.mp4"
   ```

3. **Run the system:**
   ```bash
   python src/run_detection.py
   ```

---

## Additional Resources

- **Open Images Dataset:** https://storage.googleapis.com/openimages/web/index.html
- **COCO Dataset:** https://cocodataset.org/ (includes vehicle classes)
- **ImageNet:** https://www.image-net.org/ (general object detection)
- **Waymo Open Dataset:** https://waymo.com/open/ (autonomous driving scenarios)

---

## Questions or Issues?

If you have trouble finding suitable videos or need help with specific scenarios, please refer to the main README.md or open an issue in the project repository.

