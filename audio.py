"""
YouTube Video Downloader V3
Downloads video, audio, or both — plus local audio extraction from existing videos.
"""

import os
import re
import json
from typing import Dict, List, Optional, Tuple
import yt_dlp
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ─── Default download directory ───────────────────────────────────────────────
DEFAULT_DOWNLOAD_DIR = os.path.expanduser("~/Desktop/reels/downloads")


# ══════════════════════════════════════════════════════════════════════════════
# URL VALIDATION
# ══════════════════════════════════════════════════════════════════════════════

def validate_youtube_url(url: str) -> bool:
    """
    Validate if the provided URL is a valid YouTube URL.
    Supports: regular videos, Shorts, live streams, youtu.be, mobile URLs.
    """
    youtube_regex = re.compile(
        r'(https?://)?(www\.|m\.)?'
        r'(youtube\.com/(watch\?v=|embed/|v/|shorts/|live/)|youtu\.be/)'
        r'[\w-]+',
        re.IGNORECASE
    )
    return youtube_regex.match(url) is not None


# ══════════════════════════════════════════════════════════════════════════════
# PROGRESS HOOK
# ══════════════════════════════════════════════════════════════════════════════

def download_progress_hook(d):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', 'N/A')
        speed = d.get('_speed_str', 'N/A')
        eta = d.get('_eta_str', 'N/A')
        progress = d.get('downloaded_bytes', 0)
        total = d.get('total_bytes', 1)
        if total > 0:
            bar_length = 40
            filled_length = int(bar_length * progress / total)
            bar = '█' * filled_length + '░' * (bar_length - filled_length)
            print(f'\rProgress: |{bar}| {percent} - Speed: {speed} - ETA: {eta}', end='', flush=True)
    elif d['status'] == 'finished':
        print('\n✓ Download completed, processing...')


# ══════════════════════════════════════════════════════════════════════════════
# VIDEO INFO
# ══════════════════════════════════════════════════════════════════════════════

def get_video_info(url: str) -> Optional[Dict]:
    ydl_opts = {'quiet': True, 'no_warnings': True, 'extract_flat': False}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            desc = info.get('description', '')
            return {
                'title': info.get('title', 'Unknown'),
                'author': info.get('uploader', 'Unknown'),
                'channel': info.get('channel', 'Unknown'),
                'duration': info.get('duration', 0),
                'views': info.get('view_count', 0),
                'likes': info.get('like_count', 0),
                'description': desc[:200] + '...' if len(desc) > 200 else desc,
                'thumbnail': info.get('thumbnail', ''),
                'upload_date': info.get('upload_date', ''),
                'video_id': info.get('id', ''),
                'webpage_url': info.get('webpage_url', url)
            }
    except Exception as e:
        logger.error(f"Error fetching video info: {str(e)}")
        return None


# ══════════════════════════════════════════════════════════════════════════════
# DOWNLOAD: VIDEO ONLY (no audio)
# ══════════════════════════════════════════════════════════════════════════════

def download_video_only(url: str, quality: str = 'best',
                        output_path: str = DEFAULT_DOWNLOAD_DIR,
                        filename: Optional[str] = None) -> Optional[str]:
    """
    Download video stream only (no audio track).

    Args:
        url: YouTube URL
        quality: 'best', '1080p', '720p', '480p', '360p'
        output_path: Folder to save file
        filename: Optional custom name (no extension)

    Returns:
        Path to downloaded file or None
    """
    os.makedirs(output_path, exist_ok=True)
    outtmpl = os.path.join(output_path, f"{filename}.%(ext)s" if filename else "%(title)s [video_only].%(ext)s")

    if quality == 'best':
        format_selector = 'bestvideo[ext=mp4]/bestvideo'
    elif quality in ['1080p', '720p', '480p', '360p', '240p', '144p']:
        height = quality[:-1]
        format_selector = f'bestvideo[height={height}][ext=mp4]/bestvideo[height<={height}]/bestvideo'
    else:
        format_selector = 'bestvideo[ext=mp4]/bestvideo'

    ydl_opts = {
        'format': format_selector,
        'outtmpl': outtmpl,
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [download_progress_hook],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading VIDEO ONLY: {url}  [{quality}]")
            info = ydl.extract_info(url, download=True)
            out_file = ydl.prepare_filename(info)
            logger.info(f"Saved: {out_file}")
            return out_file
    except Exception as e:
        logger.error(f"Video-only download failed: {str(e)}")
        return None


# ══════════════════════════════════════════════════════════════════════════════
# DOWNLOAD: AUDIO ONLY (from YouTube)
# ══════════════════════════════════════════════════════════════════════════════

def download_audio_only(url: str, output_path: str = DEFAULT_DOWNLOAD_DIR,
                        audio_format: str = 'mp3',
                        filename: Optional[str] = None) -> Optional[str]:
    """
    Download audio stream only (no video).

    Args:
        url: YouTube URL
        output_path: Folder to save file
        audio_format: 'mp3', 'm4a', 'wav', 'aac'
        filename: Optional custom name (no extension)

    Returns:
        Path to downloaded audio file or None
    """
    os.makedirs(output_path, exist_ok=True)
    outtmpl = os.path.join(output_path, f"{filename}.%(ext)s" if filename else "%(title)s.%(ext)s")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': outtmpl,
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [download_progress_hook],
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': audio_format,
            'preferredquality': '192',
        }],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading AUDIO ONLY: {url}  [{audio_format}]")
            info = ydl.extract_info(url, download=True)
            base = os.path.splitext(ydl.prepare_filename(info))[0]
            out_file = f"{base}.{audio_format}"
            logger.info(f"Saved: {out_file}")
            return out_file
    except Exception as e:
        logger.error(f"Audio download failed: {str(e)}")
        return None


# ══════════════════════════════════════════════════════════════════════════════
# DOWNLOAD: VIDEO + AUDIO (merged)
# ══════════════════════════════════════════════════════════════════════════════

def download_video_with_audio(url: str, quality: str = 'best',
                               output_path: str = DEFAULT_DOWNLOAD_DIR,
                               filename: Optional[str] = None) -> Optional[str]:
    """
    Download video with audio merged into a single MP4.

    Args:
        url: YouTube URL
        quality: 'best', '1080p', '720p', '480p', '360p'
        output_path: Folder to save file
        filename: Optional custom name (no extension)

    Returns:
        Path to downloaded MP4 or None
    """
    os.makedirs(output_path, exist_ok=True)
    outtmpl = os.path.join(output_path, f"{filename}.%(ext)s" if filename else "%(title)s.%(ext)s")

    if quality == 'best':
        format_selector = 'best[ext=mp4]/best'
    elif quality == 'worst':
        format_selector = 'worst[ext=mp4]/worst'
    elif quality in ['1080p', '720p', '480p', '360p', '240p', '144p']:
        height = quality[:-1]
        format_selector = f'best[height={height}]/best[height<={height}]/best'
    else:
        format_selector = 'best'

    ydl_opts = {
        'format': format_selector,
        'outtmpl': outtmpl,
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [download_progress_hook],
        'merge_output_format': 'mp4',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading VIDEO + AUDIO: {url}  [{quality}]")
            info = ydl.extract_info(url, download=True)
            out_file = ydl.prepare_filename(info)
            base, _ = os.path.splitext(out_file)
            # ffmpeg merge may rename to .mp4
            for ext in ['.mp4', '.webm', '.mkv']:
                if os.path.exists(base + ext):
                    out_file = base + ext
                    break
            logger.info(f"Saved: {out_file}")
            return out_file
    except Exception as e:
        logger.error(f"Video+audio download failed: {str(e)}")
        return None


# ══════════════════════════════════════════════════════════════════════════════
# EXTRACT AUDIO FROM LOCAL VIDEO FILE (moviepy)
# ══════════════════════════════════════════════════════════════════════════════

def extract_audio_from_video(video_filename: str, output_format: str = "mp3",
                              downloads_dir: str = DEFAULT_DOWNLOAD_DIR) -> str:
    """
    Extract audio from a local video file using moviepy.

    Args:
        video_filename: Just the filename e.g. 'myvideo.mp4' — looks in downloads_dir
        output_format: 'mp3' or 'wav' (default: 'mp3')
        downloads_dir: Folder containing the video (default: ~/Desktop/reels/downloads)

    Returns:
        Path to the saved audio file
    """
    from moviepy import VideoFileClip  # v2.x import

    video_path = os.path.join(downloads_dir, video_filename)

    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    base_name = os.path.splitext(video_filename)[0]
    audio_filename = f"{base_name}.{output_format}"
    audio_path = os.path.join(downloads_dir, audio_filename)

    print(f"Extracting audio from: {video_filename}")
    with VideoFileClip(video_path) as video:
        if video.audio is None:
            raise ValueError("No audio track found in this video.")
        video.audio.write_audiofile(audio_path)

    print(f"✓ Audio saved to: {audio_path}")
    return audio_path


# ══════════════════════════════════════════════════════════════════════════════
# OTHER UTILITIES (unchanged from V2)
# ══════════════════════════════════════════════════════════════════════════════

def download_with_subtitles(url: str, output_path: str = DEFAULT_DOWNLOAD_DIR,
                            quality: str = 'best',
                            subtitle_langs: List[str] = ['en']) -> Tuple[Optional[str], List[str]]:
    os.makedirs(output_path, exist_ok=True)
    outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")
    if quality == 'best':
        format_selector = 'best[ext=mp4]/best'
    elif quality in ['1080p', '720p', '480p', '360p']:
        height = quality[:-1]
        format_selector = f'best[height={height}]/best[height<={height}]/best'
    else:
        format_selector = 'best'

    ydl_opts = {
        'format': format_selector, 'outtmpl': outtmpl,
        'quiet': False, 'no_warnings': False,
        'progress_hooks': [download_progress_hook],
        'merge_output_format': 'mp4',
        'writesubtitles': True, 'writeautomaticsub': True,
        'subtitleslangs': subtitle_langs, 'subtitlesformat': 'srt',
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            base, _ = os.path.splitext(ydl.prepare_filename(info))
            video_path = None
            for ext in ['.mp4', '.webm', '.mkv']:
                if os.path.exists(base + ext):
                    video_path = base + ext
                    break
            subtitle_paths = []
            for lang in subtitle_langs:
                for sub_ext in [f'.{lang}.srt', f'.{lang}.vtt', f'.{lang}.ass']:
                    sub_path = base + sub_ext
                    if os.path.exists(sub_path):
                        subtitle_paths.append(sub_path)
                        break
            return video_path, subtitle_paths
    except Exception as e:
        logger.error(f"Download with subtitles failed: {str(e)}")
        return None, []


def download_playlist(playlist_url: str, output_path: str = DEFAULT_DOWNLOAD_DIR,
                      quality: str = 'best', start: int = 1,
                      end: Optional[int] = None) -> List[str]:
    downloaded_files = []
    playlist_folder = os.path.join(output_path, "%(playlist_title)s")
    format_selector = 'best[ext=mp4]/best' if quality == 'best' else \
        f'best[height={quality[:-1]}]/best[height<={quality[:-1]}]/best' \
        if quality in ['1080p','720p','480p','360p'] else 'best'
    ydl_opts = {
        'format': format_selector,
        'outtmpl': os.path.join(playlist_folder, "%(title)s.%(ext)s"),
        'quiet': False, 'no_warnings': False,
        'progress_hooks': [download_progress_hook],
        'merge_output_format': 'mp4',
        'playliststart': start, 'playlistend': end, 'ignoreerrors': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            playlist_info = ydl.extract_info(playlist_url, download=True)
            if 'entries' in playlist_info:
                for entry in playlist_info['entries']:
                    if entry:
                        base, ext = os.path.splitext(ydl.prepare_filename(entry))
                        for ext in ['.mp4', '.webm', '.mkv', ext]:
                            if os.path.exists(base + ext):
                                downloaded_files.append(base + ext)
                                break
    except Exception as e:
        logger.error(f"Playlist download failed: {str(e)}")
    return downloaded_files


def batch_download(urls: List[str], output_path: str = DEFAULT_DOWNLOAD_DIR,
                   quality: str = 'best') -> List[str]:
    downloaded_files = []
    for index, url in enumerate(urls, 1):
        print(f"\n{'='*50}\nDownloading {index}/{len(urls)}: {url}")
        if validate_youtube_url(url):
            file_path = download_video_with_audio(url, quality, output_path)
            if file_path:
                downloaded_files.append(file_path)
                print(f"✓ Success: {file_path}")
            else:
                print(f"✗ Failed: {url}")
        else:
            print(f"✗ Invalid URL: {url}")
    print(f"\n{'='*50}\nBatch done: {len(downloaded_files)}/{len(urls)} successful")
    return downloaded_files


def search_and_download(query: str, max_results: int = 5,
                        download_first: bool = False, quality: str = 'best',
                        output_path: str = DEFAULT_DOWNLOAD_DIR) -> List[Dict]:
    ydl_opts = {
        'quiet': True, 'no_warnings': True,
        'extract_flat': True, 'default_search': 'ytsearch',
        'max_downloads': max_results,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
            videos = []
            if 'entries' in result:
                for entry in result['entries']:
                    v = {
                        'title': entry.get('title'),
                        'url': f"https://www.youtube.com/watch?v={entry.get('id')}",
                        'video_id': entry.get('id'),
                        'channel': entry.get('channel'),
                        'duration': entry.get('duration'),
                        'view_count': entry.get('view_count'),
                    }
                    videos.append(v)
                    print(f"  • {v['title']}  —  {v['url']}")
            if download_first and videos:
                path = download_video_with_audio(videos[0]['url'], quality, output_path)
                videos[0]['download_path'] = path
            return videos
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        return []


# ══════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════

def _invalid_url_hint():
    print("❌ Invalid YouTube URL!")
    print("   Supported formats:")
    print("     • https://www.youtube.com/watch?v=VIDEO_ID")
    print("     • https://www.youtube.com/shorts/VIDEO_ID")
    print("     • https://youtu.be/VIDEO_ID")
    print("     • https://m.youtube.com/shorts/VIDEO_ID")


if __name__ == "__main__":
    print("YouTube Downloader V3")
    print("=" * 50)

    while True:
        print("\nOptions:")
        print("1.  Download — Video + Audio  (full MP4)")
        print("2.  Download — Video Only     (no audio)")
        print("3.  Download — Audio Only     (mp3/m4a/wav)")
        print("4.  Extract audio from local video file")
        print("5.  Download with subtitles")
        print("6.  Download playlist")
        print("7.  Batch download (multiple URLs)")
        print("8.  Search and download")
        print("9.  Get video info")
        print("0.  Exit")

        choice = input("\nEnter choice (0-9): ").strip()

        if choice == '0':
            break

        # ── 1. Video + Audio ──────────────────────────────────────────────────
        elif choice == '1':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                print("\nQuality options: best, 1080p, 720p, 480p, 360p, 240p")
                quality = input("Quality (default: best): ").strip() or 'best'
                result = download_video_with_audio(url, quality=quality)
                print(f"\n✓ Downloaded: {result}" if result else "\n✗ Download failed")
            else:
                _invalid_url_hint()

        # ── 2. Video Only ─────────────────────────────────────────────────────
        elif choice == '2':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                print("\nQuality options: best, 1080p, 720p, 480p, 360p, 240p")
                quality = input("Quality (default: best): ").strip() or 'best'
                result = download_video_only(url, quality=quality)
                print(f"\n✓ Downloaded video-only: {result}" if result else "\n✗ Download failed")
            else:
                _invalid_url_hint()

        # ── 3. Audio Only ─────────────────────────────────────────────────────
        elif choice == '3':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                fmt = input("Audio format — mp3 / m4a / wav / aac (default: mp3): ").strip() or 'mp3'
                result = download_audio_only(url, audio_format=fmt)
                print(f"\n✓ Downloaded audio: {result}" if result else "\n✗ Download failed")
            else:
                _invalid_url_hint()

        # ── 4. Extract audio from local file ──────────────────────────────────
        elif choice == '4':
            print(f"\nLooking in: {DEFAULT_DOWNLOAD_DIR}")
            video_file = input("Enter video filename (e.g. myvideo.mp4): ").strip()
            fmt = input("Output format — mp3 / wav (default: mp3): ").strip() or 'mp3'
            try:
                result = extract_audio_from_video(video_file, output_format=fmt)
                print(f"\n✓ Audio extracted: {result}")
            except (FileNotFoundError, ValueError) as e:
                print(f"\n✗ Error: {e}")

        # ── 5. Subtitles ──────────────────────────────────────────────────────
        elif choice == '5':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                langs = input("Subtitle languages (comma-separated, default: en): ").strip() or 'en'
                langs = [l.strip() for l in langs.split(',')]
                video, subs = download_with_subtitles(url, subtitle_langs=langs)
                if video:
                    print(f"\n✓ Video: {video}")
                    print(f"✓ Subtitles: {', '.join(subs)}" if subs else "  No subtitles available")
                else:
                    print("\n✗ Download failed")
            else:
                _invalid_url_hint()

        # ── 6. Playlist ───────────────────────────────────────────────────────
        elif choice == '6':
            url = input("Enter playlist URL: ").strip()
            quality = input("Quality (default: best): ").strip() or 'best'
            downloaded = download_playlist(url, quality=quality)
            print(f"\n✓ Downloaded {len(downloaded)} videos")

        # ── 7. Batch ──────────────────────────────────────────────────────────
        elif choice == '7':
            print("Enter URLs one per line. Empty line to start downloading:")
            urls = []
            while True:
                line = input("  URL: ").strip()
                if not line:
                    break
                urls.append(line)
            if urls:
                quality = input("Quality for all (default: best): ").strip() or 'best'
                batch_download(urls, quality=quality)
            else:
                print("No URLs entered.")

        # ── 8. Search ─────────────────────────────────────────────────────────
        elif choice == '8':
            query = input("Search query: ").strip()
            n = input("Number of results (default: 5): ").strip()
            max_r = int(n) if n.isdigit() else 5
            dl_first = input("Download first result? (y/n): ").strip().lower() == 'y'
            results = search_and_download(query, max_results=max_r, download_first=dl_first)
            if not results:
                print("No results found.")

        # ── 9. Info ───────────────────────────────────────────────────────────
        elif choice == '9':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                info = get_video_info(url)
                if info:
                    print(f"\n  Title   : {info['title']}")
                    print(f"  Channel : {info['channel']}")
                    print(f"  Duration: {info['duration']}s")
                    print(f"  Views   : {info['views']:,}")
                    print(f"  Likes   : {info['likes']:,}")
                else:
                    print("Failed to get video info")
            else:
                _invalid_url_hint()

        else:
            print("Invalid choice. Please enter 0-9.")

    print("\nGoodbye!")