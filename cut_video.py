# Change the first line to this:
from moviepy import VideoFileClip
import math


def split_video(file_path, chunk_duration_min=4):
    video = VideoFileClip(file_path)
    total_duration = video.duration
    chunk_size = chunk_duration_min * 60

    num_chunks = math.ceil(total_duration / chunk_size)

    for i in range(num_chunks):
        start_time = i * chunk_size
        end_time = min((i + 1) * chunk_size, total_duration)

        print(f"Exporting chunk {i + 1}...")
        # In v2.0, use .subclipped() instead of .subclip()
        chunk = video.subclipped(start_time, end_time)
        chunk.write_videofile(f"chunk_{i + 1}.mp4", codec="libx264")

    video.close()

# Usage
split_video('/Users/sumitchaudhary/Desktop/reels/downloads/Carpool with me to practice 🏏.mp4')