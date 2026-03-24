import os
from pydub import AudioSegment


def clean_path(path):
    """Cleans Mac terminal formatting: removes quotes and backslash escapes."""
    path = path.strip().strip("'\"")
    path = path.replace('\\ ', ' ')
    return path


def main():
    print("=" * 50)
    print("      🚀 AUDIO SPEEDUP (Stable Version)")
    print("=" * 50)

    raw_path = input("\n🎵 Drag and drop your audio file here and press Enter:\n   Path: ").strip()
    path = clean_path(raw_path)

    if not os.path.exists(path):
        print(f"\n❌ Still can't find the file at: {path}")
        print("💡 Tip: Try typing the path manually if dragging isn't working.")
        return

    try:
        # Load audio
        print(f"⏳ Loading {os.path.basename(path)}...")
        audio = AudioSegment.from_file(path)

        # Get Speed
        factor = float(input("\n⚡ Speed Factor (e.g., 1.4): ").strip())

        # Speed up logic
        # pydub speeds up by changing the frame rate
        fast_audio = audio._spawn(audio.raw_data, overrides={
            "frame_rate": int(audio.frame_rate * factor)
        }).set_frame_rate(audio.frame_rate)

        # Create output path
        base, ext = os.path.splitext(path)
        output_path = f"{base}_{factor}x.mp3"

        print(f"🧪 Exporting...")
        fast_audio.export(output_path, format="mp3", bitrate="192k")

        print(f"\n✅ SUCCESS!")
        print(f"📂 Saved to: {output_path}")

    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()