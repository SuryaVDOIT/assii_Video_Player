# ASCII Video Player 🎥➡️🔤
A simple Python script that plays videos directly in your terminal as ASCII art. It uses OpenCV to read video frames and convert them into text characters for display.

Features:
- Plays any .mp4 or video file as ASCII in your terminal
- Automatically resizes to fit terminal window
- Adjustable output width for better clarity
- Lightweight and fun project using pure Python + OpenCV

Installation:
1. Clone the repository:

   ```sh
   git clone https://github.com/SuryaVDOIT/assii_Video_Player.git
   cd assii_Video_Player
   ```

2. Install the dependency:

   ```sh
   python -m pip install opencv-python
   ```

Usage:

Run this command from the cloned directory to play a video in your current
terminal. Replace `my video.mp4` with a relative or absolute path to your file.
Keep the quotes if the path contains spaces.

```sh
python -c "from ascii_video import play_video; import sys; play_video(sys.argv[1])" "my video.mp4"
```

License:
This project is licensed under the MIT License – feel free to use, share, and modify.
