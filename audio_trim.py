import os
from pydub import AudioSegment


def format_time(seconds):
    """Convert seconds to mm:ss format for display."""
    m = int(seconds) // 60
    s = int(seconds) % 60
    return f"{m}m {s}s"


def get_input_file():
    """Ask user for input file path."""
    print("\n🎵 Enter the full path to your audio file:")
    print("   (e.g. /Users/sumitchaudhary/Desktop/audio/myclip.mp3)")
    path = input("   Path: ").strip().strip("'\"")

    if not os.path.exists(path):
        print(f"\n❌ File not found: {path}")
        return None
    return path


def get_output_file(input_path, suffix="_cut"):
    """Ask user for output file path, with a smart default."""
    base, ext = os.path.splitext(input_path)
    default_out = f"{base}{suffix}{ext}"

    print(f"\n💾 Output file name/path:")
    print(f"   (Press Enter to use default: {default_out})")
    out = input("   Output: ").strip().strip("'\"")

    return out if out else default_out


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


def show_audio_info(audio):
    """Display audio duration info."""
    dur = len(audio) / 1000  # pydub works in milliseconds
    print(f"\n   🎵 Audio duration: {format_time(dur)} ({dur:.1f} seconds)")
    return dur


def save_segment(segment, output_path):
    """Export a segment and print its duration."""
    fmt = get_format(output_path)
    segment.export(output_path, format=fmt)
    dur = len(segment) / 1000
    print(f"   ✅ Saved: {output_path}  [{format_time(dur)} / {dur:.1f}s]")


def cut_start(audio, duration, input_path):
    """Save the first N seconds (the part removed from the start)."""
    print(f"\n✂️  CUT FROM START")
    print(f"   How many seconds to cut from the beginning?")
    secs = float(input("   Seconds to cut: ").strip())

    if secs >= duration:
        print("❌ That's longer than the audio!")
        return

    end_ms = int(secs * 1000)
    chunk = audio[:end_ms]
    print(f"\n   Saving first {secs}s → {format_time(0)} to {format_time(secs)}")

    output_path = get_output_file(input_path, suffix="_cut_start")
    save_segment(chunk, output_path)


def cut_end(audio, duration, input_path):
    """Save the last N seconds (the part removed from the end)."""
    print(f"\n✂️  CUT FROM END")
    print(f"   How many seconds to cut from the end?")
    secs = float(input("   Seconds to cut: ").strip())

    if secs >= duration:
        print("❌ That's longer than the audio!")
        return

    start_ms = int((duration - secs) * 1000)
    chunk = audio[start_ms:]
    print(f"\n   Saving last {secs}s → {format_time(duration - secs)} to {format_time(duration)}")

    output_path = get_output_file(input_path, suffix="_cut_end")
    save_segment(chunk, output_path)


def cut_inbetween(audio, duration, input_path):
    """Save a specific middle section."""
    print(f"\n✂️  IN-BETWEEN CUT (save a specific section)")
    print(f"   Enter the START time of the section you want to SAVE:")
    start = float(input("   Start second: ").strip())

    print(f"   Enter the END time of the section you want to SAVE:")
    end = float(input("   End second: ").strip())

    if start >= end:
        print("❌ Start must be before end!")
        return
    if end > duration:
        print(f"❌ End ({end}s) exceeds audio duration ({duration:.1f}s)!")
        return

    start_ms = int(start * 1000)
    end_ms = int(end * 1000)
    chunk = audio[start_ms:end_ms]
    print(f"\n   Saving section: {format_time(start)} → {format_time(end)} ({end - start:.1f}s)")

    output_path = get_output_file(input_path, suffix="_cut_middle")
    save_segment(chunk, output_path)


def cut_both_ends(audio, duration, input_path):
    """Save the start chunk and end chunk as two separate files."""
    print(f"\n✂️  CUT BOTH ENDS")

    print(f"   How many seconds to cut from the BEGINNING?")
    remove_start = float(input("   Seconds from start: ").strip())

    print(f"   How many seconds to cut from the END?")
    remove_end = float(input("   Seconds from end: ").strip())

    if remove_start + remove_end >= duration:
        print("❌ Combined cuts exceed audio duration!")
        return

    # Start chunk
    start_chunk = audio[:int(remove_start * 1000)]
    print(f"\n   Start chunk: {format_time(0)} → {format_time(remove_start)} ({remove_start:.1f}s)")
    out_start = get_output_file(input_path, suffix="_cut_start")
    save_segment(start_chunk, out_start)

    # End chunk
    end_start_ms = int((duration - remove_end) * 1000)
    end_chunk = audio[end_start_ms:]
    print(f"\n   End chunk: {format_time(duration - remove_end)} → {format_time(duration)} ({remove_end:.1f}s)")
    out_end = get_output_file(input_path, suffix="_cut_end")
    save_segment(end_chunk, out_end)


def main():
    print("=" * 50)
    print("       🎵 AUDIO TRIMMER - Interactive Mode")
    print("=" * 50)

    # --- Get input file ---
    input_path = get_input_file()
    if not input_path:
        return

    # --- Load audio and show info ---
    try:
        ext = os.path.splitext(input_path)[1].lower().lstrip(".")
        audio = AudioSegment.from_file(input_path, format=ext)
    except Exception as e:
        print(f"\n❌ Could not open audio: {e}")
        return

    duration = show_audio_info(audio)

    # --- Choose cut type ---
    print("\n📌 What kind of cut do you want?")
    print("   1. Cut from START     (saves the first N seconds)")
    print("   2. Cut from END       (saves the last N seconds)")
    print("   3. In-between cut     (saves a specific section)")
    print("   4. Cut BOTH ends      (saves start chunk + end chunk as 2 files)")
    print("   0. Exit")

    choice = input("\n   Enter choice (0-4): ").strip()

    if choice == "1":
        cut_start(audio, duration, input_path)
    elif choice == "2":
        cut_end(audio, duration, input_path)
    elif choice == "3":
        cut_inbetween(audio, duration, input_path)
    elif choice == "4":
        cut_both_ends(audio, duration, input_path)
    elif choice == "0":
        print("\n👋 Exiting. No changes made.")
        return
    else:
        print("\n❌ Invalid choice.")
        return

    # --- Ask if they want to do another cut ---
    print("\n🔁 Do you want to make another cut?")
    again = input("   (y/n): ").strip().lower()
    if again == "y":
        main()


if __name__ == "__main__":
    main()