import re
from pathlib import Path
from pytubefix import YouTube
from pydub import AudioSegment

INVALID_WIN_CHARS = r'[<>:"/\\|?*]'


def sanitize_filename(name: str) -> str:
    # Remove characters Windows doesn't allow in file names
    clean = re.sub(INVALID_WIN_CHARS, "_", name)
    return clean.rstrip(" .")


def url_to_mp3(video_url: str):
    yt = YouTube(video_url)
    stream = yt.streams.filter(only_audio=True).first()
    if not stream:
        raise RuntimeError("No audio-only stream found.")

    safe_title = sanitize_filename(yt.title) or "audio"
    # Download with safe title (pytube adds extension automatically)
    downloaded_path_str = stream.download(filename=safe_title)
    downloaded_path = Path(downloaded_path_str)

    # Ensure output folder exists
    out_dir = Path("audio")
    out_dir.mkdir(parents=True, exist_ok=True)

    mp3_path = out_dir / f"{downloaded_path.stem}.mp3"

    # Convert with pydub (requires ffmpeg installed)
    sound = AudioSegment.from_file(downloaded_path)
    sound.export(mp3_path, format="mp3")

    # Remove original file
    downloaded_path.unlink(missing_ok=True)

    return mp3_path


def main():
    try:
        input_url = input("Enter youtube URL: ")
        out_path = url_to_mp3(input_url)
        print(f"Downloaded and converted successfully: {out_path}")
    except Exception as e:
        print(f"Error downloading from YouTube: {e}")


if __name__ == "__main__":
    main()
