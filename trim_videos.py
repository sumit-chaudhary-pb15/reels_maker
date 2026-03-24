import os
from moviepy import VideoFileClip


def format_time(seconds):
    """Convert seconds to mm:ss format for display."""
    m = int(seconds) // 60
    s = int(seconds) % 60
    return f"{m}m {s}s"


def get_input_file():
    """Ask user for input file path."""
    print("\n🎬 Enter the full path to your video file:")
    print("   (e.g. /Users/sumitchaudhary/Desktop/reels/myclip.mp4)")
    path = input("   Path: ").strip().strip("'\"")

    if not os.path.exists(path):
        print(f"\n❌ File not found: {path}")
        return None
    return path


def get_output_file(input_path):
    """Ask user for output file path, with a smart default."""
    base, ext = os.path.splitext(input_path)
    default_out = f"{base}_trimmed{ext}"

    print(f"\n💾 Output file name/path:")
    print(f"   (Press Enter to use default: {default_out})")
    out = input("   Output: ").strip().strip("'\"")

    return out if out else default_out


def show_video_info(video):
    """Display video duration info."""
    dur = video.duration
    print(f"\n   📹 Video duration: {format_time(dur)} ({dur:.1f} seconds)")
    return dur


def cut_start(video, duration):
    """Cut from the beginning — user specifies how many seconds to remove."""
    print(f"\n✂️  CUT FROM START")
    print(f"   How many seconds do you want to remove from the beginning?")
    secs = float(input("   Seconds to remove: ").strip())

    if secs >= duration:
        print("❌ That's longer than the video!")
        return None

    print(f"\n   Removing first {secs}s → keeping {format_time(secs)} to end ({format_time(duration)})")
    return video.subclipped(secs, duration)


def cut_end(video, duration):
    """Cut from the end — user specifies how many seconds to remove."""
    print(f"\n✂️  CUT FROM END")
    print(f"   How many seconds do you want to remove from the end?")
    secs = float(input("   Seconds to remove: ").strip())

    if secs >= duration:
        print("❌ That's longer than the video!")
        return None

    keep_until = duration - secs
    print(f"\n   Keeping start to {format_time(keep_until)}, removing last {secs}s")
    return video.subclipped(0, keep_until)


def cut_inbetween(video, duration):
    """Keep only a middle section — user specifies start and end timestamps."""
    print(f"\n✂️  IN-BETWEEN CUT (keep a specific section)")
    print(f"   Enter the START time of the section you want to KEEP:")
    start = float(input("   Start second: ").strip())

    print(f"   Enter the END time of the section you want to KEEP:")
    end = float(input("   End second: ").strip())

    if start >= end:
        print("❌ Start must be before end!")
        return None
    if end > duration:
        print(f"❌ End ({end}s) exceeds video duration ({duration:.1f}s)!")
        return None

    print(f"\n   Keeping section: {format_time(start)} → {format_time(end)} ({end - start:.1f}s)")
    return video.subclipped(start, end)


def cut_both_ends(video, duration):
    """Cut from both start and end — user specifies how much to remove from each."""
    print(f"\n✂️  CUT BOTH ENDS")

    print(f"   How many seconds to remove from the BEGINNING?")
    remove_start = float(input("   Remove from start: ").strip())

    print(f"   How many seconds to remove from the END?")
    remove_end = float(input("   Remove from end: ").strip())

    keep_end = duration - remove_end

    if remove_start >= keep_end:
        print("❌ Nothing left after cutting both ends!")
        return None

    print(f"\n   Keeping: {format_time(remove_start)} → {format_time(keep_end)}")
    return video.subclipped(remove_start, keep_end)


def main():
    print("=" * 50)
    print("       🎬 VIDEO TRIMMER - Interactive Mode")
    print("=" * 50)

    # --- Get input file ---
    input_path = get_input_file()
    if not input_path:
        return

    # --- Load video and show info ---
    try:
        video = VideoFileClip(input_path)
    except Exception as e:
        print(f"\n❌ Could not open video: {e}")
        return

    duration = show_video_info(video)

    # --- Choose cut type ---
    print("\n📌 What kind of cut do you want?")
    print("   1. Cut from START     (remove first N seconds)")
    print("   2. Cut from END       (remove last N seconds)")
    print("   3. In-between cut     (keep only a specific section)")
    print("   4. Cut BOTH ends      (remove from start AND end)")
    print("   0. Exit")

    choice = input("\n   Enter choice (0-4): ").strip()

    trimmed = None

    if choice == "1":
        trimmed = cut_start(video, duration)
    elif choice == "2":
        trimmed = cut_end(video, duration)
    elif choice == "3":
        trimmed = cut_inbetween(video, duration)
    elif choice == "4":
        trimmed = cut_both_ends(video, duration)
    elif choice == "0":
        print("\n👋 Exiting. No changes made.")
        video.close()
        return
    else:
        print("\n❌ Invalid choice.")
        video.close()
        return

    if trimmed is None:
        video.close()
        return

    # --- Get output path ---
    output_path = get_output_file(input_path)

    # --- Write output ---
    print(f"\n⏳ Rendering trimmed video...")
    try:
        trimmed.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac"
        )
        print(f"\n✅ Done! Saved to: {output_path}")
    except Exception as e:
        print(f"\n❌ Error writing file: {e}")
    finally:
        video.close()

    # --- Ask if they want to do another cut ---
    print("\n🔁 Do you want to make another cut?")
    again = input("   (y/n): ").strip().lower()
    if again == "y":
        main()


if __name__ == "__main__":
    main()