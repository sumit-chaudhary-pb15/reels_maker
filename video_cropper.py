import os
from moviepy import VideoFileClip


def format_time(seconds):
    m = int(seconds) // 60
    s = int(seconds) % 60
    return f"{m}m {s}s"


def get_input_file():
    print("\n🎬 Enter the full path to your video file:")
    print("   (e.g. /Users/sumitchaudhary/Desktop/reels/myclip.mp4)")
    path = input("   Path: ").strip().strip("'\"")

    if not os.path.exists(path):
        print(f"\n❌ File not found: {path}")
        return None
    return path


def get_output_file(input_path):
    base, ext = os.path.splitext(input_path)
    default_out = f"{base}_cropped{ext}"

    print(f"\n💾 Output file name/path:")
    print(f"   (Press Enter to use default: {default_out})")
    out = input("   Output: ").strip().strip("'\"")

    return out if out else default_out


def show_video_info(video):
    w = int(video.w)
    h = int(video.h)
    dur = video.duration
    print(f"\n   📹 Resolution : {w} x {h} pixels")
    print(f"   ⏱  Duration   : {format_time(dur)} ({dur:.1f}s)")
    return w, h


def crop_from_top(video, width, height):
    """Remove X pixels from the top — keep everything below."""
    print(f"\n✂️  CROP FROM TOP")
    print(f"   Current height: {height}px")
    print(f"   How many pixels do you want to remove from the TOP?")
    pixels = int(input("   Pixels to remove: ").strip())

    if pixels >= height:
        print("❌ That's more than the full height!")
        return None

    new_height = height - pixels
    print(f"\n   Removing top {pixels}px → keeping rows {pixels}px to {height}px")
    print(f"   New resolution: {width} x {new_height}")

    # x1, y1 = top-left corner; x2, y2 = bottom-right corner
    return video.cropped(x1=0, y1=pixels, x2=width, y2=height)


def crop_from_bottom(video, width, height):
    """Remove X pixels from the bottom — keep everything above."""
    print(f"\n✂️  CROP FROM BOTTOM")
    print(f"   Current height: {height}px")
    print(f"   How many pixels do you want to remove from the BOTTOM?")
    pixels = int(input("   Pixels to remove: ").strip())

    if pixels >= height:
        print("❌ That's more than the full height!")
        return None

    new_height = height - pixels
    print(f"\n   Removing bottom {pixels}px → keeping rows 0px to {new_height}px")
    print(f"   New resolution: {width} x {new_height}")

    return video.cropped(x1=0, y1=0, x2=width, y2=new_height)


def crop_inbetween(video, width, height):
    """Keep only a pixel band between Y-start and Y-end."""
    print(f"\n✂️  IN-BETWEEN CROP (keep a specific pixel band)")
    print(f"   Current height: {height}px  (0 = top, {height} = bottom)")
    print(f"\n   Enter the TOP pixel row to start keeping from:")
    y1 = int(input("   Start pixel (y1): ").strip())

    print(f"   Enter the BOTTOM pixel row to stop keeping at:")
    y2 = int(input("   End pixel   (y2): ").strip())

    if y1 >= y2:
        print("❌ Start pixel must be less than end pixel!")
        return None
    if y2 > height:
        print(f"❌ End pixel ({y2}) exceeds video height ({height}px)!")
        return None

    new_height = y2 - y1
    print(f"\n   Keeping rows {y1}px → {y2}px")
    print(f"   New resolution: {width} x {new_height}")

    return video.cropped(x1=0, y1=y1, x2=width, y2=y2)


def main():
    print("=" * 52)
    print("       🎬 VIDEO CROPPER - Interactive Mode")
    print("=" * 52)
    print("   Crops video vertically (removes pixel rows).")
    print("   Audio is preserved as-is.")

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

    width, height = show_video_info(video)

    # --- Choose crop type ---
    print("\n📌 Where do you want to crop from?")
    print("   1. Crop from TOP       (remove X pixels from top)")
    print("   2. Crop from BOTTOM    (remove X pixels from bottom)")
    print("   3. In-between crop     (keep only a specific pixel band)")
    print("   0. Exit")

    choice = input("\n   Enter choice (0-3): ").strip()

    cropped = None

    if choice == "1":
        cropped = crop_from_top(video, width, height)
    elif choice == "2":
        cropped = crop_from_bottom(video, width, height)
    elif choice == "3":
        cropped = crop_inbetween(video, width, height)
    elif choice == "0":
        print("\n👋 Exiting. No changes made.")
        video.close()
        return
    else:
        print("\n❌ Invalid choice.")
        video.close()
        return

    if cropped is None:
        video.close()
        return

    # --- Get output path ---
    output_path = get_output_file(input_path)

    # --- Write output ---
    print(f"\n⏳ Rendering cropped video...")
    try:
        cropped.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac"
        )
        print(f"\n✅ Done! Saved to: {output_path}")
    except Exception as e:
        print(f"\n❌ Error writing file: {e}")
    finally:
        video.close()

    # --- Ask if they want to do another crop ---
    print("\n🔁 Do you want to make another crop?")
    again = input("   (y/n): ").strip().lower()
    if again == "y":
        main()


if __name__ == "__main__":
    main()
