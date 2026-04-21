"""Test script for VideoConverterWorker."""
import os
import sys
import time
from PyQt6.QtCore import QCoreApplication
from gui.core.video_converter import VideoConverterWorker

# Create dummy app
app = QCoreApplication(sys.argv)

# Create dummy images
if not os.path.exists("test_imgs"):
    os.makedirs("test_imgs")
    
import shutil
# Create simple colored images
# Since we don't have PIL/cv2 maybe, let's just create empty files?
# FFmpeg needs valid image files.
# Let's assume we can't easily generate valid images without dependencies.
# We will check if we have Pillow or valid images.
# Alternatively, use ffmpeg to generate test images!

print("Generating test images using ffmpeg...")
for i in range(10):
    cmd = f'ffmpeg -y -f lavfi -i color=c=red:s=640x480:d=0.1 -frames:v 1 test_imgs/img_{i:03d}.png'
    os.system(cmd)

images = [os.path.abspath(f"test_imgs/img_{i:03d}.png") for i in range(10)]
output = os.path.abspath("test_output.mp4")

print(f"Testing conversion of {len(images)} images to {output}")

worker = VideoConverterWorker(images, output, fps=10)

def on_finished(success, msg):
    print(f"Finished: success={success}, msg={msg}")
    app.quit()

def on_error(msg):
    print(f"Error: {msg}")

def on_progress(data):
    print(f"Progress: {data}")

worker.finished.connect(on_finished)
worker.error.connect(on_error)
worker.progress.connect(on_progress)

worker.start()

# Run event loop
app.exec()

print("Test complete.")
