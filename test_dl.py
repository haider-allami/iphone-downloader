import base64
import os
import tempfile
import unittest
from unittest import mock
from urllib.parse import unquote

import yt_dlp

import dl


def encode(text):
    return base64.b64encode(text.encode()).decode()


class CheckUrl(unittest.TestCase):
    def test_accepts_supported_sites(self):
        for url in (
            "https://www.youtube.com/watch?v=abcdefghijk&t=1",
            "https://youtu.be/abcdefghijk",
            "https://vm.tiktok.com/ZMabc/",
            "https://www.instagram.com/reel/abc/",
        ):
            self.assertEqual(dl.check_url(encode(url)), url)

    def test_rejects_everything_else(self):
        for url in (
            "https://example.com/video",
            "https://youtube.com.evil.com/watch",
            "https://notyoutube.com/watch",
            "https://youtube.com@evil.com/",
            "https://user:pw@youtube.com/",
            "http://youtube.com/watch",
            "file:///etc/passwd",
            "--exec=whoami",
            "",
        ):
            with self.assertRaises(ValueError, msg=url):
                dl.check_url(encode(url))

    def test_rejects_raw_text(self):
        with self.assertRaises(ValueError):
            dl.check_url("https://youtube.com; rm -rf ~")


class Extractors(unittest.TestCase):
    def test_only_chosen_sites_are_loaded(self):
        with yt_dlp.YoutubeDL({"allowed_extractors": dl.ALLOWED_EXTRACTORS, "quiet": True}) as ydl:
            names = [ie.IE_NAME.lower() for ie in ydl._ies.values()]
            for url in (
                "https://www.youtube.com/watch?v=abcdefghijk",
                "https://www.youtube.com/shorts/abcdefghijk",
                "https://www.tiktok.com/@a/video/7000000000000000000",
                "https://vm.tiktok.com/ZMabc123/",
                "https://www.instagram.com/reel/abcdefghijk/",
            ):
                self.assertTrue(any(ie.suitable(url) for ie in ydl._ies.values()), url)
        self.assertNotIn("generic", names)
        self.assertTrue(all(n.startswith(("youtube", "tiktok", "vm.tiktok", "instagram")) for n in names), names)


class Formats(unittest.TestCase):
    def pick(self, options):
        formats = [
            {"format_id": "vp9", "url": "https://x/1", "ext": "webm", "vcodec": "vp9", "acodec": "none", "height": 2160, "width": 3840},
            {"format_id": "avc", "url": "https://x/2", "ext": "mp4", "vcodec": "avc1.64", "acodec": "none", "height": 1080, "width": 1920},
            {"format_id": "low", "url": "https://x/3", "ext": "mp4", "vcodec": "avc1.42", "acodec": "mp4a.40.2", "height": 360, "width": 640},
            {"format_id": "m4a", "url": "https://x/4", "ext": "m4a", "vcodec": "none", "acodec": "mp4a.40.2", "abr": 128},
        ]
        options = {k: v for k, v in options.items() if k != "postprocessors"}
        with yt_dlp.YoutubeDL({**options, "quiet": True, "simulate": True}) as ydl:
            info = ydl.process_ie_result(
                {"id": "1", "title": "t", "extractor": "x", "formats": formats}, download=False)
        return info["format_id"]

    def test_iphone_friendly_choice(self):
        self.assertEqual(self.pick(dl.VIDEO), "avc+m4a")
        self.assertEqual(self.pick(dl.AUDIO), "m4a")


class Main(unittest.TestCase):
    def run_main(self, args, **patches):
        with mock.patch.object(dl.subprocess, "run") as opened, \
                mock.patch.object(dl.sys, "argv", ["dl.py", *args]):
            if patches:
                with mock.patch.multiple(dl, **patches):
                    dl.main()
            else:
                dl.main()
        command = opened.call_args.args[0]
        self.assertEqual(command.count(" "), 1)
        return unquote(command.split("&text=")[1])

    def test_error_goes_back_to_shortcut(self):
        self.assertTrue(self.run_main(["video", encode("https://example.com")]).startswith("FOUT: "))

    def test_success_and_cleanup(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {"SHORTCUTS": folder}):
            for name in ("dl-oud.mp4", "foto.jpg"):
                open(os.path.join(folder, name), "w").close()
            result = self.run_main(["video", encode("https://youtu.be/abcdefghijk")],
                                   download=lambda *a: "dl-nieuw.mp4")
            self.assertEqual(result, "dl-nieuw.mp4")
            self.assertEqual(os.listdir(folder), ["foto.jpg"])


if __name__ == "__main__":
    unittest.main()
