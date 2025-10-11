import cv2
import numpy as np
import os
import time
import sys
import shutil
import threading
import simpleaudio as sa
import subprocess
import tempfile
import atexit
import signal

ASCII_GRADIENT = " .:=*#@"
TEMP_FILES = []

def get_terminal_size():
    size = shutil.get_terminal_size((80, 40))
    return size.columns, size.lines - 2

def frame_to_ascii(frame, width, height):
    frame = cv2.resize(frame, (width, height))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    ascii_frame = ""
    for row in gray:
        for pixel in row:
            if pixel < 55:
                ascii_frame += " "
            else:
                index = int((pixel / 255) * (len(ASCII_GRADIENT) - 1))
                ascii_frame += ASCII_GRADIENT[index]
        ascii_frame += "\n"
    return ascii_frame

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def play_audio(audio_file):
    wave_obj = sa.WaveObject.from_wave_file(audio_file)
    play_obj = wave_obj.play()
    play_obj.wait_done()

def play_video_ascii(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error: Could not open the video.")
        sys.exit(1)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    frame_time = 1 / fps
    try:
        while True:
            ret, frame = cap.read()
            if not ret or frame is None or frame.size == 0:
                break
            WIDTH, HEIGHT = get_terminal_size()
            ascii_frame = frame_to_ascii(frame, WIDTH, HEIGHT)
            if ascii_frame.strip():  # only print non-empty frames
                clear_console()
                print(ascii_frame)
                time.sleep(frame_time)
    finally:
        time.sleep(0.05)
        cap.release()

def blink_white_black_sequence(duration=0.3):
    WIDTH, HEIGHT = get_terminal_size()
    white_frame = ("\n".join([ASCII_GRADIENT[-1] * WIDTH] * HEIGHT))
    black_frame = ("\n".join([" " * WIDTH] * HEIGHT))
    
    # Sequence: white-black-white-black-white
    frames = [white_frame, black_frame, white_frame, black_frame, white_frame]
    
    for frame in frames:
        clear_console()
        print(frame)
        time.sleep(duration)
    
    clear_console()  # Clear before starting video

def cleanup_temp():
    for path in TEMP_FILES:
        if os.path.exists(path):
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
            except:
                pass

atexit.register(cleanup_temp)
signal.signal(signal.SIGINT, lambda sig, frame: sys.exit(0))
signal.signal(signal.SIGTERM, lambda sig, frame: sys.exit(0))

if __name__ == "__main__":
    video_path = input("Enter the full path to your video file: ").strip().strip("'\"")
    if not os.path.exists(video_path):
        print("Error: File does not exist.")
        sys.exit(1)

    temp_dir = tempfile.mkdtemp()
    TEMP_FILES.append(temp_dir)

    temp_video_path = os.path.join(temp_dir, os.path.basename(video_path))
    shutil.copy(video_path, temp_video_path)

    video_name = os.path.splitext(os.path.basename(video_path))[0]
    temp_audio_path = os.path.join(temp_dir, f"{video_name}.wav")
    TEMP_FILES.append(temp_audio_path)

    print("Extracting audio...")
    ffmpeg_cmd = [
        "ffmpeg",
        "-i", temp_video_path,
        "-ac", "2",
        "-ar", "44100",
        "-vn",
        temp_audio_path
    ]
    subprocess.run(ffmpeg_cmd, check=True)

    # Blink white-black-white-black-white sequence
    blink_white_black_sequence(duration=0.3)

    audio_thread = threading.Thread(target=play_audio, args=(temp_audio_path,), daemon=True)
    audio_thread.start()

    play_video_ascii(temp_video_path)
    audio_thread.join()
