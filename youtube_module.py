"""
YouTube Video Downloader V2
A modular Python script using yt-dlp for reliable YouTube video downloading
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


def validate_youtube_url(url: str) -> bool:
    """
    Validate if the provided URL is a valid YouTube URL.
    Supports: regular videos, Shorts, live streams, youtu.be, mobile URLs.

    Args:
        url: The URL string to validate

    Returns:
        bool: True if valid YouTube URL, False otherwise
    """
    youtube_regex = re.compile(
        r'(https?://)?(www\.|m\.)?'
        r'(youtube\.com/(watch\?v=|embed/|v/|shorts/|live/)|youtu\.be/)'
        r'[\w-]+',
        re.IGNORECASE
    )
    return youtube_regex.match(url) is not None


def get_video_info(url: str) -> Optional[Dict]:
    """
    Retrieve video information from YouTube URL.

    Args:
        url: YouTube video URL

    Returns:
        Dict containing video information or None if error
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            return {
                'title': info.get('title', 'Unknown'),
                'author': info.get('uploader', 'Unknown'),
                'channel': info.get('channel', 'Unknown'),
                'duration': info.get('duration', 0),
                'views': info.get('view_count', 0),
                'likes': info.get('like_count', 0),
                'description': info.get('description', '')[:200] + '...' if len(info.get('description', '')) > 200 else info.get('description', ''),
                'thumbnail': info.get('thumbnail', ''),
                'upload_date': info.get('upload_date', ''),
                'video_id': info.get('id', ''),
                'webpage_url': info.get('webpage_url', url)
            }
    except Exception as e:
        logger.error(f"Error fetching video info: {str(e)}")
        return None


def get_available_formats(url: str) -> Optional[List[Dict]]:
    """
    Get all available download formats for a video.

    Args:
        url: YouTube video URL

    Returns:
        List of dictionaries containing format information
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = []

            for f in info.get('formats', []):
                format_info = {
                    'format_id': f.get('format_id'),
                    'ext': f.get('ext'),
                    'quality': f.get('quality'),
                    'resolution': f.get('resolution', 'audio only'),
                    'fps': f.get('fps'),
                    'filesize': f.get('filesize'),
                    'filesize_mb': round(f.get('filesize', 0) / (1024 * 1024), 2) if f.get('filesize') else None,
                    'vcodec': f.get('vcodec'),
                    'acodec': f.get('acodec'),
                    'format_note': f.get('format_note', ''),
                }

                # Determine if it's video, audio, or both
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    format_info['type'] = 'video+audio'
                elif f.get('vcodec') != 'none':
                    format_info['type'] = 'video only'
                elif f.get('acodec') != 'none':
                    format_info['type'] = 'audio only'
                else:
                    format_info['type'] = 'unknown'

                formats.append(format_info)

            return formats
    except Exception as e:
        logger.error(f"Error getting formats: {str(e)}")
        return None


def download_video(url: str, quality: str = 'best', output_path: str = './downloads',
                  filename: Optional[str] = None) -> Optional[str]:
    """
    Download a YouTube video with specified quality.

    Args:
        url: YouTube video URL
        quality: Quality option ('best', 'worst', '1080p', '720p', '480p', '360p', etc.)
        output_path: Directory to save the downloaded video
        filename: Optional custom filename (without extension)

    Returns:
        Path to downloaded file or None if error
    """
    os.makedirs(output_path, exist_ok=True)

    if filename:
        outtmpl = os.path.join(output_path, f"{filename}.%(ext)s")
    else:
        outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")

    # Set format based on quality preference
    if quality == 'best':
        format_selector = 'best[ext=mp4]/best'
    elif quality == 'worst':
        format_selector = 'worst[ext=mp4]/worst'
    elif quality in ['1080p', '720p', '480p', '360p', '240p', '144p']:
        height = quality[:-1]
        format_selector = f'best[height={height}]/best[height<={height}]/best'
    elif quality == 'audio':
        format_selector = 'bestaudio[ext=m4a]/bestaudio'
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
            logger.info(f"Starting download: {url}")
            logger.info(f"Quality: {quality}")
            logger.info(f"Output path: {output_path}")

            info = ydl.extract_info(url, download=True)

            filename = ydl.prepare_filename(info)
            if '.' in filename:
                base, ext = os.path.splitext(filename)
                if os.path.exists(base + '.mp4'):
                    filename = base + '.mp4'
                elif not os.path.exists(filename):
                    for ext in ['.mp4', '.webm', '.mkv']:
                        if os.path.exists(base + ext):
                            filename = base + ext
                            break

            logger.info(f"Download completed: {filename}")
            return filename

    except Exception as e:
        logger.error(f"Download failed: {str(e)}")
        return None


def download_audio_only(url: str, output_path: str = './downloads',
                        audio_format: str = 'mp3', filename: Optional[str] = None) -> Optional[str]:
    """
    Download only the audio from a YouTube video.

    Args:
        url: YouTube video URL
        output_path: Directory to save the audio file
        audio_format: Output audio format (mp3, m4a, wav, etc.)
        filename: Optional custom filename (without extension)

    Returns:
        Path to downloaded audio file or None if error
    """
    os.makedirs(output_path, exist_ok=True)

    if filename:
        outtmpl = os.path.join(output_path, f"{filename}.%(ext)s")
    else:
        outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")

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
            logger.info(f"Downloading audio: {url}")
            logger.info(f"Format: {audio_format}")

            info = ydl.extract_info(url, download=True)

            base_filename = ydl.prepare_filename(info)
            base_filename = os.path.splitext(base_filename)[0]
            audio_filename = f"{base_filename}.{audio_format}"

            logger.info(f"Audio download completed: {audio_filename}")
            return audio_filename

    except Exception as e:
        logger.error(f"Audio download failed: {str(e)}")
        return None


def download_playlist(playlist_url: str, output_path: str = './downloads',
                     quality: str = 'best', start: int = 1, end: Optional[int] = None) -> List[str]:
    """
    Download videos from a YouTube playlist.

    Args:
        playlist_url: YouTube playlist URL
        output_path: Directory to save videos
        quality: Quality preference for all videos
        start: Starting video index (1-based)
        end: Ending video index (None for all videos)

    Returns:
        List of downloaded file paths
    """
    downloaded_files = []
    playlist_folder = os.path.join(output_path, "%(playlist_title)s")

    if quality == 'best':
        format_selector = 'best[ext=mp4]/best'
    elif quality in ['1080p', '720p', '480p', '360p']:
        height = quality[:-1]
        format_selector = f'best[height={height}]/best[height<={height}]/best'
    else:
        format_selector = 'best'

    ydl_opts = {
        'format': format_selector,
        'outtmpl': os.path.join(playlist_folder, "%(title)s.%(ext)s"),
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [download_progress_hook],
        'merge_output_format': 'mp4',
        'playliststart': start,
        'playlistend': end,
        'ignoreerrors': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading playlist: {playlist_url}")

            playlist_info = ydl.extract_info(playlist_url, download=True)

            if 'entries' in playlist_info:
                for entry in playlist_info['entries']:
                    if entry:
                        filename = ydl.prepare_filename(entry)
                        base, ext = os.path.splitext(filename)
                        for ext in ['.mp4', '.webm', '.mkv', ext]:
                            if os.path.exists(base + ext):
                                downloaded_files.append(base + ext)
                                break

            logger.info(f"Playlist download completed. Downloaded {len(downloaded_files)} videos")
            return downloaded_files

    except Exception as e:
        logger.error(f"Playlist download failed: {str(e)}")
        return downloaded_files


def download_with_subtitles(url: str, output_path: str = './downloads',
                           quality: str = 'best', subtitle_langs: List[str] = ['en']) -> Tuple[Optional[str], List[str]]:
    """
    Download video along with subtitles/captions if available.

    Args:
        url: YouTube video URL
        output_path: Directory to save video and subtitles
        quality: Video quality preference
        subtitle_langs: List of subtitle language codes (e.g., ['en', 'es', 'fr'])

    Returns:
        Tuple of (video_path, list_of_subtitle_paths)
    """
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
        'format': format_selector,
        'outtmpl': outtmpl,
        'quiet': False,
        'no_warnings': False,
        'progress_hooks': [download_progress_hook],
        'merge_output_format': 'mp4',
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': subtitle_langs,
        'subtitlesformat': 'srt',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading video with subtitles: {url}")
            logger.info(f"Subtitle languages: {', '.join(subtitle_langs)}")

            info = ydl.extract_info(url, download=True)

            video_filename = ydl.prepare_filename(info)
            base, ext = os.path.splitext(video_filename)

            video_path = None
            for ext in ['.mp4', '.webm', '.mkv', ext]:
                if os.path.exists(base + ext):
                    video_path = base + ext
                    break

            subtitle_paths = []
            for lang in subtitle_langs:
                for sub_ext in [f'.{lang}.srt', f'.{lang}.vtt', f'.{lang}.ass']:
                    sub_path = base + sub_ext
                    if os.path.exists(sub_path):
                        subtitle_paths.append(sub_path)
                        logger.info(f"Subtitle found: {sub_path}")
                        break

            if not subtitle_paths:
                logger.info("No subtitles were downloaded (might not be available)")

            return video_path, subtitle_paths

    except Exception as e:
        logger.error(f"Download with subtitles failed: {str(e)}")
        return None, []


def batch_download(urls: List[str], output_path: str = './downloads',
                  quality: str = 'best') -> List[str]:
    """
    Download multiple YouTube videos from a list of URLs.

    Args:
        urls: List of YouTube video URLs
        output_path: Directory to save videos
        quality: Quality preference for all videos

    Returns:
        List of successfully downloaded file paths
    """
    downloaded_files = []

    for index, url in enumerate(urls, 1):
        logger.info(f"\n{'='*50}")
        logger.info(f"Downloading video {index}/{len(urls)}")
        logger.info(f"URL: {url}")

        if validate_youtube_url(url):
            file_path = download_video(url, quality, output_path)
            if file_path:
                downloaded_files.append(file_path)
                logger.info(f"✓ Success: {file_path}")
            else:
                logger.warning(f"✗ Failed: {url}")
        else:
            logger.error(f"✗ Invalid URL: {url}")

    logger.info(f"\n{'='*50}")
    logger.info(f"Batch download completed: {len(downloaded_files)}/{len(urls)} successful")
    return downloaded_files


def download_progress_hook(d):
    """
    Progress hook for yt-dlp to display download progress.
    """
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


def get_video_metadata(url: str, save_to_file: bool = False,
                       output_path: str = './downloads') -> Optional[Dict]:
    """
    Get comprehensive metadata for a video and optionally save to JSON file.

    Args:
        url: YouTube video URL
        save_to_file: Whether to save metadata to a JSON file
        output_path: Directory to save metadata file

    Returns:
        Dictionary containing comprehensive metadata
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            metadata = {
                'title': info.get('title'),
                'video_id': info.get('id'),
                'url': info.get('webpage_url'),
                'duration': info.get('duration'),
                'duration_string': info.get('duration_string'),
                'upload_date': info.get('upload_date'),
                'uploader': info.get('uploader'),
                'uploader_id': info.get('uploader_id'),
                'uploader_url': info.get('uploader_url'),
                'channel': info.get('channel'),
                'channel_id': info.get('channel_id'),
                'channel_url': info.get('channel_url'),
                'view_count': info.get('view_count'),
                'like_count': info.get('like_count'),
                'comment_count': info.get('comment_count'),
                'average_rating': info.get('average_rating'),
                'age_limit': info.get('age_limit'),
                'categories': info.get('categories'),
                'tags': info.get('tags'),
                'description': info.get('description'),
                'thumbnail': info.get('thumbnail'),
                'thumbnails': info.get('thumbnails'),
                'subtitles_available': list(info.get('subtitles', {}).keys()),
                'automatic_captions_available': list(info.get('automatic_captions', {}).keys()),
                'chapters': info.get('chapters'),
                'is_live': info.get('is_live'),
                'was_live': info.get('was_live'),
                'availability': info.get('availability'),
                'formats_count': len(info.get('formats', [])),
            }

            if save_to_file:
                os.makedirs(output_path, exist_ok=True)
                filename = os.path.join(output_path, f"{info.get('id', 'video')}_metadata.json")
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)
                logger.info(f"Metadata saved to: {filename}")

            return metadata

    except Exception as e:
        logger.error(f"Error getting metadata: {str(e)}")
        return None


def search_and_download(query: str, max_results: int = 5,
                       download_first: bool = False, quality: str = 'best',
                       output_path: str = './downloads') -> List[Dict]:
    """
    Search YouTube for videos and optionally download them.

    Args:
        query: Search query string
        max_results: Maximum number of results to return
        download_first: If True, downloads the first result automatically
        quality: Quality preference for download
        output_path: Directory to save videos

    Returns:
        List of search results with video information
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
        'default_search': 'ytsearch',
        'max_downloads': max_results,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            search_query = f"ytsearch{max_results}:{query}"
            logger.info(f"Searching for: {query}")

            result = ydl.extract_info(search_query, download=False)

            videos = []
            if 'entries' in result:
                for entry in result['entries']:
                    video_info = {
                        'title': entry.get('title'),
                        'url': f"https://www.youtube.com/watch?v={entry.get('id')}",
                        'video_id': entry.get('id'),
                        'channel': entry.get('channel'),
                        'duration': entry.get('duration'),
                        'view_count': entry.get('view_count'),
                    }
                    videos.append(video_info)
                    logger.info(f"Found: {video_info['title']} - {video_info['url']}")

            if download_first and videos:
                first_video = videos[0]
                logger.info(f"\nDownloading first result: {first_video['title']}")
                download_path = download_video(first_video['url'], quality, output_path)
                first_video['downloaded'] = download_path is not None
                first_video['download_path'] = download_path

            return videos

    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        return []


if __name__ == "__main__":
    print("YouTube Video Downloader V2 (yt-dlp)")
    print("=" * 50)

    while True:
        print("\nOptions:")
        print("1. Download video")
        print("2. Download audio only")
        print("3. Download with subtitles")
        print("4. Get video info")
        print("5. Search and download")
        print("6. Download playlist")
        print("0. Exit")

        choice = input("\nEnter choice (0-6): ").strip()

        if choice == '0':
            break

        elif choice == '1':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                print("\nQuality options: best, 1080p, 720p, 480p, 360p")
                quality = input("Enter quality (default: best): ").strip() or 'best'
                result = download_video(url, quality=quality)
                if result:
                    print(f"\n✓ Downloaded: {result}")
                else:
                    print("\n✗ Download failed")
            else:
                print("❌ Invalid YouTube URL!")
                print("Supported formats:")
                print("  • https://www.youtube.com/watch?v=VIDEO_ID")
                print("  • https://www.youtube.com/shorts/VIDEO_ID")
                print("  • https://youtu.be/VIDEO_ID")
                print("  • https://m.youtube.com/shorts/VIDEO_ID")

        elif choice == '2':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                format_choice = input("Audio format (mp3/m4a/wav, default: mp3): ").strip() or 'mp3'
                result = download_audio_only(url, audio_format=format_choice)
                if result:
                    print(f"\n✓ Downloaded audio: {result}")
                else:
                    print("\n✗ Audio download failed")
            else:
                print("❌ Invalid YouTube URL!")

        elif choice == '3':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                langs = input("Subtitle languages (comma-separated, default: en): ").strip() or 'en'
                langs = [lang.strip() for lang in langs.split(',')]
                video, subs = download_with_subtitles(url, subtitle_langs=langs)
                if video:
                    print(f"\n✓ Video: {video}")
                    if subs:
                        print(f"✓ Subtitles: {', '.join(subs)}")
                    else:
                        print("No subtitles available")
                else:
                    print("\n✗ Download failed")
            else:
                print("❌ Invalid YouTube URL!")

        elif choice == '4':
            url = input("Enter YouTube URL: ").strip()
            if validate_youtube_url(url):
                info = get_video_info(url)
                if info:
                    print(f"\nTitle: {info['title']}")
                    print(f"Author: {info['author']}")
                    print(f"Duration: {info['duration']} seconds")
                    print(f"Views: {info['views']:,}")
                    print(f"Likes: {info['likes']:,}")
                else:
                    print("Failed to get video info")
            else:
                print("❌ Invalid YouTube URL!")

        elif choice == '5':
            query = input("Enter search query: ").strip()
            download = input("Download first result? (y/n): ").strip().lower() == 'y'
            results = search_and_download(query, max_results=5, download_first=download)
            if not results:
                print("No results found")

        elif choice == '6':
            url = input("Enter playlist URL: ").strip()
            quality = input("Quality (default: best): ").strip() or 'best'
            downloaded = download_playlist(url, quality=quality)
            print(f"\n✓ Downloaded {len(downloaded)} videos")

    print("\nGoodbye!")

# """
# YouTube Video Downloader V2
# A modular Python script using yt-dlp for reliable YouTube video downloading
# """
#
# import os
# import re
# import json
# from typing import Dict, List, Optional, Tuple
# import yt_dlp
# import logging
#
# # Configure logging
# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(levelname)s - %(message)s'
# )
# logger = logging.getLogger(__name__)
#
#
# def validate_youtube_url(url: str) -> bool:
#     """
#     Validate if the provided URL is a valid YouTube URL.
#
#     Args:
#         url: The URL string to validate
#
#     Returns:
#         bool: True if valid YouTube URL, False otherwise
#     """
#     youtube_regex = re.compile(
#         r'(https?://)?(www\.)?(youtube\.com/(watch\?v=|embed/|v/)|youtu\.be/)[\w-]+',
#         re.IGNORECASE
#     )
#     return youtube_regex.match(url) is not None
#
#
# def get_video_info(url: str) -> Optional[Dict]:
#     """
#     Retrieve video information from YouTube URL.
#
#     Args:
#         url: YouTube video URL
#
#     Returns:
#         Dict containing video information or None if error
#     """
#     ydl_opts = {
#         'quiet': True,
#         'no_warnings': True,
#         'extract_flat': False,
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             info = ydl.extract_info(url, download=False)
#
#             return {
#                 'title': info.get('title', 'Unknown'),
#                 'author': info.get('uploader', 'Unknown'),
#                 'channel': info.get('channel', 'Unknown'),
#                 'duration': info.get('duration', 0),
#                 'views': info.get('view_count', 0),
#                 'likes': info.get('like_count', 0),
#                 'description': info.get('description', '')[:200] + '...' if len(info.get('description', '')) > 200 else info.get('description', ''),
#                 'thumbnail': info.get('thumbnail', ''),
#                 'upload_date': info.get('upload_date', ''),
#                 'video_id': info.get('id', ''),
#                 'webpage_url': info.get('webpage_url', url)
#             }
#     except Exception as e:
#         logger.error(f"Error fetching video info: {str(e)}")
#         return None
#
#
# def get_available_formats(url: str) -> Optional[List[Dict]]:
#     """
#     Get all available download formats for a video.
#
#     Args:
#         url: YouTube video URL
#
#     Returns:
#         List of dictionaries containing format information
#     """
#     ydl_opts = {
#         'quiet': True,
#         'no_warnings': True,
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             info = ydl.extract_info(url, download=False)
#             formats = []
#
#             for f in info.get('formats', []):
#                 format_info = {
#                     'format_id': f.get('format_id'),
#                     'ext': f.get('ext'),
#                     'quality': f.get('quality'),
#                     'resolution': f.get('resolution', 'audio only'),
#                     'fps': f.get('fps'),
#                     'filesize': f.get('filesize'),
#                     'filesize_mb': round(f.get('filesize', 0) / (1024 * 1024), 2) if f.get('filesize') else None,
#                     'vcodec': f.get('vcodec'),
#                     'acodec': f.get('acodec'),
#                     'format_note': f.get('format_note', ''),
#                 }
#
#                 # Determine if it's video, audio, or both
#                 if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
#                     format_info['type'] = 'video+audio'
#                 elif f.get('vcodec') != 'none':
#                     format_info['type'] = 'video only'
#                 elif f.get('acodec') != 'none':
#                     format_info['type'] = 'audio only'
#                 else:
#                     format_info['type'] = 'unknown'
#
#                 formats.append(format_info)
#
#             return formats
#     except Exception as e:
#         logger.error(f"Error getting formats: {str(e)}")
#         return None
#
#
# def download_video(url: str, quality: str = 'best', output_path: str = './downloads',
#                   filename: Optional[str] = None) -> Optional[str]:
#     """
#     Download a YouTube video with specified quality.
#
#     Args:
#         url: YouTube video URL
#         quality: Quality option ('best', 'worst', '1080p', '720p', '480p', '360p', etc.)
#         output_path: Directory to save the downloaded video
#         filename: Optional custom filename (without extension)
#
#     Returns:
#         Path to downloaded file or None if error
#     """
#     # Create output directory if it doesn't exist
#     os.makedirs(output_path, exist_ok=True)
#
#     # Configure output template
#     if filename:
#         outtmpl = os.path.join(output_path, f"{filename}.%(ext)s")
#     else:
#         outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")
#
#     # Set format based on quality preference
#     if quality == 'best':
#         format_selector = 'best[ext=mp4]/best'
#     elif quality == 'worst':
#         format_selector = 'worst[ext=mp4]/worst'
#     elif quality in ['1080p', '720p', '480p', '360p', '240p', '144p']:
#         # Try to get video+audio in specified quality, fallback to best with that height
#         height = quality[:-1]
#         format_selector = f'best[height={height}]/best[height<={height}]/best'
#     elif quality == 'audio':
#         format_selector = 'bestaudio[ext=m4a]/bestaudio'
#     else:
#         format_selector = 'best'
#
#     ydl_opts = {
#         'format': format_selector,
#         'outtmpl': outtmpl,
#         'quiet': False,
#         'no_warnings': False,
#         'progress_hooks': [download_progress_hook],
#         'merge_output_format': 'mp4',  # Prefer mp4 format
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             logger.info(f"Starting download: {url}")
#             logger.info(f"Quality: {quality}")
#             logger.info(f"Output path: {output_path}")
#
#             # Download the video
#             info = ydl.extract_info(url, download=True)
#
#             # Get the actual filename
#             filename = ydl.prepare_filename(info)
#             # Handle merged files (video+audio)
#             if '.' in filename:
#                 base, ext = os.path.splitext(filename)
#                 if os.path.exists(base + '.mp4'):
#                     filename = base + '.mp4'
#                 elif not os.path.exists(filename):
#                     # Try with different extensions
#                     for ext in ['.mp4', '.webm', '.mkv']:
#                         if os.path.exists(base + ext):
#                             filename = base + ext
#                             break
#
#             logger.info(f"Download completed: {filename}")
#             return filename
#
#     except Exception as e:
#         logger.error(f"Download failed: {str(e)}")
#         return None
#
#
# def download_audio_only(url: str, output_path: str = './downloads',
#                         audio_format: str = 'mp3', filename: Optional[str] = None) -> Optional[str]:
#     """
#     Download only the audio from a YouTube video.
#
#     Args:
#         url: YouTube video URL
#         output_path: Directory to save the audio file
#         audio_format: Output audio format (mp3, m4a, wav, etc.)
#         filename: Optional custom filename (without extension)
#
#     Returns:
#         Path to downloaded audio file or None if error
#     """
#     os.makedirs(output_path, exist_ok=True)
#
#     if filename:
#         outtmpl = os.path.join(output_path, f"{filename}.%(ext)s")
#     else:
#         outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")
#
#     ydl_opts = {
#         'format': 'bestaudio/best',
#         'outtmpl': outtmpl,
#         'quiet': False,
#         'no_warnings': False,
#         'progress_hooks': [download_progress_hook],
#         'postprocessors': [{
#             'key': 'FFmpegExtractAudio',
#             'preferredcodec': audio_format,
#             'preferredquality': '192',
#         }],
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             logger.info(f"Downloading audio: {url}")
#             logger.info(f"Format: {audio_format}")
#
#             info = ydl.extract_info(url, download=True)
#
#             # Get the actual filename with audio extension
#             base_filename = ydl.prepare_filename(info)
#             base_filename = os.path.splitext(base_filename)[0]
#             audio_filename = f"{base_filename}.{audio_format}"
#
#             logger.info(f"Audio download completed: {audio_filename}")
#             return audio_filename
#
#     except Exception as e:
#         logger.error(f"Audio download failed: {str(e)}")
#         return None
#
#
# def download_playlist(playlist_url: str, output_path: str = './downloads',
#                      quality: str = 'best', start: int = 1, end: Optional[int] = None) -> List[str]:
#     """
#     Download videos from a YouTube playlist.
#
#     Args:
#         playlist_url: YouTube playlist URL
#         output_path: Directory to save videos
#         quality: Quality preference for all videos
#         start: Starting video index (1-based)
#         end: Ending video index (None for all videos)
#
#     Returns:
#         List of downloaded file paths
#     """
#     downloaded_files = []
#
#     # Create playlist folder
#     playlist_folder = os.path.join(output_path, "%(playlist_title)s")
#
#     # Set format based on quality
#     if quality == 'best':
#         format_selector = 'best[ext=mp4]/best'
#     elif quality in ['1080p', '720p', '480p', '360p']:
#         height = quality[:-1]
#         format_selector = f'best[height={height}]/best[height<={height}]/best'
#     else:
#         format_selector = 'best'
#
#     ydl_opts = {
#         'format': format_selector,
#         'outtmpl': os.path.join(playlist_folder, "%(title)s.%(ext)s"),
#         'quiet': False,
#         'no_warnings': False,
#         'progress_hooks': [download_progress_hook],
#         'merge_output_format': 'mp4',
#         'playliststart': start,
#         'playlistend': end,
#         'ignoreerrors': True,  # Continue on error
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             logger.info(f"Downloading playlist: {playlist_url}")
#
#             # Extract playlist info
#             playlist_info = ydl.extract_info(playlist_url, download=True)
#
#             # Get downloaded files
#             if 'entries' in playlist_info:
#                 for entry in playlist_info['entries']:
#                     if entry:
#                         filename = ydl.prepare_filename(entry)
#                         # Handle different extensions
#                         base, ext = os.path.splitext(filename)
#                         for ext in ['.mp4', '.webm', '.mkv', ext]:
#                             if os.path.exists(base + ext):
#                                 downloaded_files.append(base + ext)
#                                 break
#
#             logger.info(f"Playlist download completed. Downloaded {len(downloaded_files)} videos")
#             return downloaded_files
#
#     except Exception as e:
#         logger.error(f"Playlist download failed: {str(e)}")
#         return downloaded_files
#
#
# def download_with_subtitles(url: str, output_path: str = './downloads',
#                            quality: str = 'best', subtitle_langs: List[str] = ['en']) -> Tuple[Optional[str], List[str]]:
#     """
#     Download video along with subtitles/captions if available.
#
#     Args:
#         url: YouTube video URL
#         output_path: Directory to save video and subtitles
#         quality: Video quality preference
#         subtitle_langs: List of subtitle language codes to download (e.g., ['en', 'es', 'fr'])
#
#     Returns:
#         Tuple of (video_path, list_of_subtitle_paths)
#     """
#     os.makedirs(output_path, exist_ok=True)
#
#     outtmpl = os.path.join(output_path, "%(title)s.%(ext)s")
#
#     # Set format based on quality
#     if quality == 'best':
#         format_selector = 'best[ext=mp4]/best'
#     elif quality in ['1080p', '720p', '480p', '360p']:
#         height = quality[:-1]
#         format_selector = f'best[height={height}]/best[height<={height}]/best'
#     else:
#         format_selector = 'best'
#
#     ydl_opts = {
#         'format': format_selector,
#         'outtmpl': outtmpl,
#         'quiet': False,
#         'no_warnings': False,
#         'progress_hooks': [download_progress_hook],
#         'merge_output_format': 'mp4',
#         'writesubtitles': True,
#         'writeautomaticsub': True,  # Download auto-generated subtitles if available
#         'subtitleslangs': subtitle_langs,
#         'subtitlesformat': 'srt',
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             logger.info(f"Downloading video with subtitles: {url}")
#             logger.info(f"Subtitle languages: {', '.join(subtitle_langs)}")
#
#             info = ydl.extract_info(url, download=True)
#
#             # Get video filename
#             video_filename = ydl.prepare_filename(info)
#             base, ext = os.path.splitext(video_filename)
#
#             # Check for video file
#             video_path = None
#             for ext in ['.mp4', '.webm', '.mkv', ext]:
#                 if os.path.exists(base + ext):
#                     video_path = base + ext
#                     break
#
#             # Check for subtitle files
#             subtitle_paths = []
#             for lang in subtitle_langs:
#                 for sub_ext in [f'.{lang}.srt', f'.{lang}.vtt', f'.{lang}.ass']:
#                     sub_path = base + sub_ext
#                     if os.path.exists(sub_path):
#                         subtitle_paths.append(sub_path)
#                         logger.info(f"Subtitle found: {sub_path}")
#                         break
#
#             if not subtitle_paths:
#                 logger.info("No subtitles were downloaded (might not be available)")
#
#             return video_path, subtitle_paths
#
#     except Exception as e:
#         logger.error(f"Download with subtitles failed: {str(e)}")
#         return None, []
#
#
# def batch_download(urls: List[str], output_path: str = './downloads',
#                   quality: str = 'best') -> List[str]:
#     """
#     Download multiple YouTube videos from a list of URLs.
#
#     Args:
#         urls: List of YouTube video URLs
#         output_path: Directory to save videos
#         quality: Quality preference for all videos
#
#     Returns:
#         List of successfully downloaded file paths
#     """
#     downloaded_files = []
#
#     for index, url in enumerate(urls, 1):
#         logger.info(f"\n{'='*50}")
#         logger.info(f"Downloading video {index}/{len(urls)}")
#         logger.info(f"URL: {url}")
#
#         if validate_youtube_url(url):
#             file_path = download_video(url, quality, output_path)
#             if file_path:
#                 downloaded_files.append(file_path)
#                 logger.info(f"✓ Success: {file_path}")
#             else:
#                 logger.warning(f"✗ Failed: {url}")
#         else:
#             logger.error(f"✗ Invalid URL: {url}")
#
#     logger.info(f"\n{'='*50}")
#     logger.info(f"Batch download completed: {len(downloaded_files)}/{len(urls)} successful")
#     return downloaded_files
#
#
# def download_progress_hook(d):
#     """
#     Progress hook for yt-dlp to display download progress.
#
#     Args:
#         d: Dictionary containing download progress information
#     """
#     if d['status'] == 'downloading':
#         percent = d.get('_percent_str', 'N/A')
#         speed = d.get('_speed_str', 'N/A')
#         eta = d.get('_eta_str', 'N/A')
#
#         # Create progress bar
#         progress = d.get('downloaded_bytes', 0)
#         total = d.get('total_bytes', 1)
#
#         if total > 0:
#             bar_length = 40
#             filled_length = int(bar_length * progress / total)
#             bar = '█' * filled_length + '░' * (bar_length - filled_length)
#             print(f'\rProgress: |{bar}| {percent} - Speed: {speed} - ETA: {eta}', end='', flush=True)
#
#     elif d['status'] == 'finished':
#         print('\n✓ Download completed, processing...')
#
#
# def get_video_metadata(url: str, save_to_file: bool = False,
#                        output_path: str = './downloads') -> Optional[Dict]:
#     """
#     Get comprehensive metadata for a video and optionally save to JSON file.
#
#     Args:
#         url: YouTube video URL
#         save_to_file: Whether to save metadata to a JSON file
#         output_path: Directory to save metadata file
#
#     Returns:
#         Dictionary containing comprehensive metadata
#     """
#     ydl_opts = {
#         'quiet': True,
#         'no_warnings': True,
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             info = ydl.extract_info(url, download=False)
#
#             # Extract relevant metadata
#             metadata = {
#                 'title': info.get('title'),
#                 'video_id': info.get('id'),
#                 'url': info.get('webpage_url'),
#                 'duration': info.get('duration'),
#                 'duration_string': info.get('duration_string'),
#                 'upload_date': info.get('upload_date'),
#                 'uploader': info.get('uploader'),
#                 'uploader_id': info.get('uploader_id'),
#                 'uploader_url': info.get('uploader_url'),
#                 'channel': info.get('channel'),
#                 'channel_id': info.get('channel_id'),
#                 'channel_url': info.get('channel_url'),
#                 'view_count': info.get('view_count'),
#                 'like_count': info.get('like_count'),
#                 'comment_count': info.get('comment_count'),
#                 'average_rating': info.get('average_rating'),
#                 'age_limit': info.get('age_limit'),
#                 'categories': info.get('categories'),
#                 'tags': info.get('tags'),
#                 'description': info.get('description'),
#                 'thumbnail': info.get('thumbnail'),
#                 'thumbnails': info.get('thumbnails'),
#                 'subtitles_available': list(info.get('subtitles', {}).keys()),
#                 'automatic_captions_available': list(info.get('automatic_captions', {}).keys()),
#                 'chapters': info.get('chapters'),
#                 'is_live': info.get('is_live'),
#                 'was_live': info.get('was_live'),
#                 'availability': info.get('availability'),
#                 'formats_count': len(info.get('formats', [])),
#             }
#
#             if save_to_file:
#                 os.makedirs(output_path, exist_ok=True)
#                 filename = os.path.join(output_path, f"{info.get('id', 'video')}_metadata.json")
#                 with open(filename, 'w', encoding='utf-8') as f:
#                     json.dump(metadata, f, indent=2, ensure_ascii=False)
#                 logger.info(f"Metadata saved to: {filename}")
#
#             return metadata
#
#     except Exception as e:
#         logger.error(f"Error getting metadata: {str(e)}")
#         return None
#
#
# def search_and_download(query: str, max_results: int = 5,
#                        download_first: bool = False, quality: str = 'best',
#                        output_path: str = './downloads') -> List[Dict]:
#     """
#     Search YouTube for videos and optionally download them.
#
#     Args:
#         query: Search query string
#         max_results: Maximum number of results to return
#         download_first: If True, downloads the first result automatically
#         quality: Quality preference for download
#         output_path: Directory to save videos
#
#     Returns:
#         List of search results with video information
#     """
#     ydl_opts = {
#         'quiet': True,
#         'no_warnings': True,
#         'extract_flat': True,
#         'default_search': 'ytsearch',
#         'max_downloads': max_results,
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             search_query = f"ytsearch{max_results}:{query}"
#             logger.info(f"Searching for: {query}")
#
#             result = ydl.extract_info(search_query, download=False)
#
#             videos = []
#             if 'entries' in result:
#                 for entry in result['entries']:
#                     video_info = {
#                         'title': entry.get('title'),
#                         'url': f"https://www.youtube.com/watch?v={entry.get('id')}",
#                         'video_id': entry.get('id'),
#                         'channel': entry.get('channel'),
#                         'duration': entry.get('duration'),
#                         'view_count': entry.get('view_count'),
#                     }
#                     videos.append(video_info)
#
#                     logger.info(f"Found: {video_info['title']} - {video_info['url']}")
#
#             # Download first result if requested
#             if download_first and videos:
#                 first_video = videos[0]
#                 logger.info(f"\nDownloading first result: {first_video['title']}")
#                 download_path = download_video(first_video['url'], quality, output_path)
#                 first_video['downloaded'] = download_path is not None
#                 first_video['download_path'] = download_path
#
#             return videos
#
#     except Exception as e:
#         logger.error(f"Search failed: {str(e)}")
#         return []
#
#
# if __name__ == "__main__":
#     # Interactive CLI
#     print("YouTube Video Downloader V2 (yt-dlp)")
#     print("=" * 50)
#
#     while True:
#         print("\nOptions:")
#         print("1. Download video")
#         print("2. Download audio only")
#         print("3. Download with subtitles")
#         print("4. Get video info")
#         print("5. Search and download")
#         print("6. Download playlist")
#         print("0. Exit")
#
#         choice = input("\nEnter choice (0-6): ").strip()
#
#         if choice == '0':
#             break
#
#         elif choice == '1':
#             url = input("Enter YouTube URL: ").strip()
#             if validate_youtube_url(url):
#                 print("\nQuality options: best, 1080p, 720p, 480p, 360p")
#                 quality = input("Enter quality (default: best): ").strip() or 'best'
#                 result = download_video(url, quality=quality)
#                 if result:
#                     print(f"\n✓ Downloaded: {result}")
#                 else:
#                     print("\n✗ Download failed")
#             else:
#                 print("Invalid YouTube URL!")
#
#         elif choice == '2':
#             url = input("Enter YouTube URL: ").strip()
#             if validate_youtube_url(url):
#                 format_choice = input("Audio format (mp3/m4a/wav, default: mp3): ").strip() or 'mp3'
#                 result = download_audio_only(url, audio_format=format_choice)
#                 if result:
#                     print(f"\n✓ Downloaded audio: {result}")
#                 else:
#                     print("\n✗ Audio download failed")
#             else:
#                 print("Invalid YouTube URL!")
#
#         elif choice == '3':
#             url = input("Enter YouTube URL: ").strip()
#             if validate_youtube_url(url):
#                 langs = input("Subtitle languages (comma-separated, default: en): ").strip() or 'en'
#                 langs = [lang.strip() for lang in langs.split(',')]
#                 video, subs = download_with_subtitles(url, subtitle_langs=langs)
#                 if video:
#                     print(f"\n✓ Video: {video}")
#                     if subs:
#                         print(f"✓ Subtitles: {', '.join(subs)}")
#                     else:
#                         print("No subtitles available")
#                 else:
#                     print("\n✗ Download failed")
#             else:
#                 print("Invalid YouTube URL!")
#
#         elif choice == '4':
#             url = input("Enter YouTube URL: ").strip()
#             if validate_youtube_url(url):
#                 info = get_video_info(url)
#                 if info:
#                     print(f"\nTitle: {info['title']}")
#                     print(f"Author: {info['author']}")
#                     print(f"Duration: {info['duration']} seconds")
#                     print(f"Views: {info['views']:,}")
#                     print(f"Likes: {info['likes']:,}")
#                 else:
#                     print("Failed to get video info")
#             else:
#                 print("Invalid YouTube URL!")
#
#         elif choice == '5':
#             query = input("Enter search query: ").strip()
#             download = input("Download first result? (y/n): ").strip().lower() == 'y'
#             results = search_and_download(query, max_results=5, download_first=download)
#             if not results:
#                 print("No results found")
#
#         elif choice == '6':
#             url = input("Enter playlist URL: ").strip()
#             quality = input("Quality (default: best): ").strip() or 'best'
#             downloaded = download_playlist(url, quality=quality)
#             print(f"\n✓ Downloaded {len(downloaded)} videos")
#
#     print("\nGoodbye!")