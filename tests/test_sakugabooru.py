"""Run offline with python -B -m unittest discover -s tests."""
import contextlib
from email.message import Message
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "03_可安装Skills套件/ouyang-taste-radar/scripts"))
import build_taste_board_html as board
import sakugabooru_cli as cli


MEDIA = b"offline test data"
POST = dict(id=17, tags="impact_frames smears", file_ext="mp4", file_size=len(MEDIA),
            file_url="/data/test.mp4", preview_url="//www.sakugabooru.com/data/test.jpg",
            md5=hashlib.md5(MEDIA, usedforsecurity=False).hexdigest())


def response(body, mime="application/json"):
    data = io.BytesIO(body if isinstance(body, bytes) else json.dumps(body).encode())
    data.headers = Message()
    data.headers["Content-Type"] = mime
    return data


class SakugaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        network = patch.object(cli, "request")
        self.request = network.start()
        self.addCleanup(network.stop)

    def invoke(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["cli", *args]), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = cli.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def test_search_and_board(self):
        self.request.return_value = response([POST])
        path = self.root / "检索结果" / "hits.json"
        code, output, err = self.invoke("search", "--tags", "冲击帧 -烟雾 rating:s order:score",
                                        "--page", "2", "--limit", "3", "--json", "--out", str(path))
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(output), json.loads(path.read_text(encoding="utf-8")))
        params = parse_qs(urlsplit(self.request.call_args.args[0]).query)
        self.assertEqual(params, {"tags": ["impact_frames -smoke rating:s order:score"], "limit": ["3"], "page": ["2"]})
        item, = board.prepare_items(json.loads(output), self.root, self.root)
        self.assertEqual(item["tags"], ["impact_frames", "smears"])
        self.assertEqual(item["video_url"], cli.BASE_URL + POST["file_url"])
        self.assertEqual(item["preview_url"], "https:" + POST["preview_url"])
        again, = board.prepare_items([item.copy()], self.root, self.root)
        self.assertEqual(again, item)

    def test_original_board_input_and_embedded_text(self):
        path, out = self.root / "samples.json", self.root / "sub" / "board.html"
        sample = dict(id="a", tags=["tag"], title="</script><script>test()</script>", prompt_zh="示例")
        path.write_text(json.dumps([sample]), encoding="utf-8")
        with patch.object(sys, "argv", ["board", "--input", str(path), "--output", str(out)]):
            board.main()
        html = out.read_text(encoding="utf-8")
        self.assertNotIn(sample["title"], html)
        self.assertEqual(json.loads(html.split("const ITEMS = ", 1)[1].split(";\n", 1)[0]), [sample])

    def test_tag_fragment_and_empty_result(self):
        self.request.return_value = response([])
        code, output, err = self.invoke("tags", "--name", "中村丰", "--json")
        self.assertEqual(code, 0, err)
        self.assertIn("name=yutaka_nakamura", self.request.call_args.args[0])
        self.assertEqual(json.loads(output), [])

    def test_bad_api_and_wrong_id(self):
        for data in [b"<html>", {"success": False}, [], [dict(POST, id=18)]]:
            self.request.return_value = response(data)
            code, out, err = self.invoke("show", "--id", "17", "--json")
            self.assertNotEqual(code, 0)
            self.assertFalse(out)
            self.assertIn("Error", err)

    def test_reject_external_media(self):
        for link in ["file:///tmp/foo", "//elsewhere.invalid/a", "https://www.sakugabooru.com@elsewhere.invalid/"]:
            with self.assertRaises(ValueError):
                cli.site_url(link)

    def test_download_sidecar_and_local_playback(self):
        args = ("download", "--id", "17", "--delay", "0", "--out-dir", str(self.root))
        self.request.side_effect = [response([POST]), response(MEDIA, "video/mp4"), response([POST])]
        self.assertEqual(self.invoke(*args)[0], 0)
        meta = json.loads((self.root / "sakuga_17.json").read_text(encoding="utf-8"))
        self.assertEqual((self.root / "sakuga_17.mp4").read_bytes(), MEDIA)
        item, = board.prepare_items(meta, self.root, self.root / "board")
        self.assertEqual(item["video_url"], "../sakuga_17.mp4")
        self.assertNotEqual(self.invoke(*args)[0], 0)
        self.assertEqual(self.request.call_count, 3)

    def test_failed_download_preserves_previous_files(self):
        media = self.root / "sakuga_17.mp4"
        media.write_bytes(b"previous")
        for body in [b"", b"short", b"x" * len(MEDIA), TimeoutError()]:
            result = body if isinstance(body, Exception) else response(body, "video/mp4")
            self.request.side_effect = [response([POST]), result]
            code, _, _ = self.invoke("download", "--id", "17", "--delay", "0", "--out-dir", str(self.root), "--force")
            self.assertNotEqual(code, 0)
            self.assertEqual(media.read_bytes(), b"previous")
            self.assertEqual(list(self.root.iterdir()), [media])


if __name__ == "__main__":
    unittest.main()
