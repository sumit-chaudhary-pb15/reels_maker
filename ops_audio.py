import os
from pydub import AudioSegment


def format_time(seconds):
    """Convert seconds to mm:ss format for display."""
    m = int(seconds) // 60
    s = int(seconds) % 60
    return f"{m}m {s}s"


def get_format(output_path):
    """Derive export format from file extension."""
    ext = os.path.splitext(output_path)[1].lower().lstrip(".")
    format_map = {
        "mp3": "mp3",
        "wav": "wav",
        "ogg": "ogg",
        "flac": "flac",
        "aac": "adts",
        "m4a": "mp4",
    }
    return format_map.get(ext, ext)


# ─────────────────────────────────────────────
#  OPTION 1 — SPEED UP AUDIO
# ─────────────────────────────────────────────

def speed_audio():
    print("\n" + "=" * 50)
    print("       ⚡ SPEED UP AUDIO")
    print("=" * 50)

    # Input file
    print("\n🎵 Enter the full path to your audio file:")
    input_path = input("   Path: ").strip().strip("'\"")

    if not os.path.exists(input_path):
        print(f"\n❌ File not found: {input_path}")
        return

    # Load audio
    try:
        ext = os.path.splitext(input_path)[1].lower().lstrip(".")
        audio = AudioSegment.from_file(input_path, format=ext)
    except Exception as e:
        print(f"\n❌ Could not open audio: {e}")
        return

    original_dur = len(audio) / 1000
    print(f"\n   🎵 Duration: {format_time(original_dur)} ({original_dur:.1f}s)")

    # Speed factor
    print("\n⚡ Enter speed multiplier:")
    print("   Examples: 1.5 = 50% faster | 2.0 = double speed | 0.5 = half speed")
    speed = float(input("   Speed (e.g. 1.5): ").strip())

    if speed <= 0:
        print("❌ Speed must be a positive number!")
        return

    # Apply speed by changing frame rate then resetting it
    # This keeps pitch-shifted feel (like a tape speed-up)
    # For pitch-neutral speed change, we alter frame_rate then export
    print(f"\n⏳ Applying {speed}x speed...")
    new_frame_rate = int(audio.frame_rate * speed)
    sped_up = audio._spawn(audio.raw_data, overrides={"frame_rate": new_frame_rate})
    sped_up = sped_up.set_frame_rate(audio.frame_rate)

    new_dur = len(sped_up) / 1000
    print(f"   Original duration : {format_time(original_dur)} ({original_dur:.1f}s)")
    print(f"   New duration      : {format_time(new_dur)} ({new_dur:.1f}s)")

    # Output file
    base, file_ext = os.path.splitext(input_path)
    default_out = f"{base}_speed{speed}x{file_ext}"
    print(f"\n💾 Output file path:")
    print(f"   (Press Enter to use default: {default_out})")
    out = input("   Output: ").strip().strip("'\"")
    output_path = out if out else default_out

    try:
        sped_up.export(output_path, format=get_format(output_path))
        print(f"\n✅ Done! Saved to: {output_path}")
    except Exception as e:
        print(f"\n❌ Error saving file: {e}")


# ─────────────────────────────────────────────
#  OPTION 2 — MERGE AUDIO FROM FOLDER
# ─────────────────────────────────────────────

SUPPORTED_EXTENSIONS = (".mp3", ".wav", ".ogg", ".flac", ".aac", ".m4a")


def merge_audio():
    print("\n" + "=" * 50)
    print("       🔗 MERGE AUDIO FILES FROM FOLDER")
    print("=" * 50)

    # Folder path
    print("\n📁 Enter the folder path containing audio files:")
    folder = input("   Folder: ").strip().strip("'\"")

    if not os.path.isdir(folder):
        print(f"\n❌ Folder not found: {folder}")
        return

    # Find all audio files, sorted by name
    all_files = sorted([
        f for f in os.listdir(folder)
        if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS
    ])

    if not all_files:
        print(f"\n❌ No supported audio files found in: {folder}")
        print(f"   Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}")
        return

    print(f"\n   Found {len(all_files)} audio file(s) — will merge in this order:")
    for i, f in enumerate(all_files, 1):
        print(f"   {i:>2}. {f}")

    # Confirm order or let user reorder
    print("\n🔀 Files will be merged in alphabetical order.")
    print("   To change order, rename your files (e.g. 01_intro.mp3, 02_main.mp3)")
    confirm = input("\n   Proceed with this order? (y/n): ").strip().lower()
    if confirm != "y":
        print("\n👋 Merge cancelled. Rename files and try again.")
        return

    # Optional silence gap between clips
    print("\n⏸  Add silence between clips? (Enter 0 for no gap)")
    gap_ms = int(float(input("   Gap in milliseconds (e.g. 500 = 0.5s): ").strip()))

    # Merge
    print(f"\n⏳ Merging {len(all_files)} files...")
    combined = AudioSegment.empty()
    silence = AudioSegment.silent(duration=gap_ms) if gap_ms > 0 else None

    for i, filename in enumerate(all_files):
        filepath = os.path.join(folder, filename)
        ext = os.path.splitext(filename)[1].lower().lstrip(".")
        try:
            segment = AudioSegment.from_file(filepath, format=ext)
            dur = len(segment) / 1000
            print(f"   ✔ {filename}  [{format_time(dur)}]")
            combined += segment
            if silence and i < len(all_files) - 1:
                combined += silence
        except Exception as e:
            print(f"   ⚠️  Skipped {filename}: {e}")

    total_dur = len(combined) / 1000
    print(f"\n   Total merged duration: {format_time(total_dur)} ({total_dur:.1f}s)")

    # Output file
    default_out = os.path.join(folder, "merged_output.mp3")
    print(f"\n💾 Output file path:")
    print(f"   (Press Enter to use default: {default_out})")
    out = input("   Output: ").strip().strip("'\"")
    output_path = out if out else default_out

    try:
        combined.export(output_path, format=get_format(output_path))
        print(f"\n✅ Done! Merged file saved to: {output_path}")
    except Exception as e:
        print(f"\n❌ Error saving file: {e}")


# ─────────────────────────────────────────────
#  MAIN MENU
# ─────────────────────────────────────────────

def main():
    print("=" * 50)
    print("       🎵 AUDIO TOOLS - Interactive Mode")
    print("=" * 50)

    print("\n📌 What do you want to do?")
    print("   1. Speed up / slow down an audio file")
    print("   2. Merge all audio files in a folder")
    print("   0. Exit")

    choice = input("\n   Enter choice (0-2): ").strip()

    if choice == "1":
        speed_audio()
    elif choice == "2":
        merge_audio()
    elif choice == "0":
        print("\n👋 Exiting.")
        return
    else:
        print("\n❌ Invalid choice.")
        return

    # Ask to do another action
    print("\n🔁 Do you want to do something else?")
    again = input("   (y/n): ").strip().lower()
    if again == "y":
        main()


if __name__ == "__main__":
    main()