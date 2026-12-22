import base64
import binascii
import os
import re
import subprocess
import sys
from urllib.parse import quote, urlsplit

import yt_dlp

ALLOWED_DOMAINS = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com")
ALLOWED_EXTRACTORS = [r"youtube(:.*)?", r"tiktok(:.*)?", r"vm\.tiktok", r"instagram(:.*)?"]
CALLBACK = "Downloader klaar"
PREFIX = "dl-"

VIDEO = {
    "format": (
        "bv*[vcodec~='^(avc|h264|hev|hvc|h265)']+ba[ext=m4a]"
        "/b[ext=mp4][vcodec~='^(avc|h264|hev|hvc|h265)']"
        "/b[ext=mp4]"
    ),
    "format_sort": ["res:1080", "vcodec:h264", "acodec:aac"],
    "merge_output_format": "mp4",
}
AUDIO = {
    "format": "ba[ext=m4a]/ba/b",
    "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}],
}


def check_url(encoded):
    try:
        url = base64.b64decode(encoded, validate=True).decode("utf-8").strip()
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
    except (binascii.Error, UnicodeDecodeError, ValueError):
        raise ValueError("Dit is geen geldige link.")
    if parts.scheme != "https" or parts.username or parts.password:
        raise ValueError("Alleen gewone https-links werken.")
    if not any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS):
        raise ValueError("Alleen links van YouTube, TikTok en Instagram werken.")
    return url


def clean_up(folder):
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if name.startswith(PREFIX) and os.path.isfile(path):
            os.remove(path)


def download(url, mode, folder):
    options = {
        **(AUDIO if mode == "audio" else VIDEO),
        "allowed_extractors": ALLOWED_EXTRACTORS,
        "noplaylist": True,
        "playlist_items": "1",
        "restrictfilenames": True,
        "outtmpl": os.path.join(folder, PREFIX + "%(title).60B.%(ext)s"),
        "color": "never",
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url)
    if info and "entries" in info:
        info = next(iter(info["entries"]), None)
    files = (info or {}).get("requested_downloads") or []
    if not files:
        raise ValueError("Geen video gevonden in deze link.")
    return os.path.basename(files[0]["filepath"])


def run(args):
    if len(args) != 2 or args[0] not in ("video", "audio"):
        raise ValueError("Gebruik: python3 dl.py video|audio <link in base64>")
    url = check_url(args[1])
    folder = os.environ.get("SHORTCUTS") or os.getcwd()
    clean_up(folder)
    return download(url, args[0], folder)


def main():
    try:
        result = run(sys.argv[1:])
    except Exception as error:
        message = re.sub(r"\s+", " ", str(error)).strip()
        result = "FOUT: " + message[:300]
    print(result)
    subprocess.run(
        f"open shortcuts://run-shortcut?name={quote(CALLBACK, safe='')}"
        f"&input=text&text={quote(result, safe='')}"
    )


if __name__ == "__main__":
    main()
