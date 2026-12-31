"""Offline tests for project setup and edit decisions."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1] / "03_可安装Skills套件"
INIT = KIT / "ouyang-ai-film-router/scripts/init_film_workspace.py"
INDEX = KIT / "ouyang-frame-qa-surgeon/scripts/update_asset_index.py"


class ProductionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "asset-index.json"

    def call(self, script, *args, error=False):
        result = subprocess.run([sys.executable, "-X", "utf8", str(script), *args], cwd=self.root,
                                capture_output=True, encoding="utf-8")
        if error:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_new_project_and_repeat(self):
        self.call(INIT, "--dir", ".", "--title", "门厅")
        story = self.root / "STORY.md"
        self.assertIn("门厅", story.read_text(encoding="utf-8"))
        story.write_text("定稿保留", encoding="utf-8")
        self.call(INIT, "--dir", ".")
        self.assertEqual(story.read_text(encoding="utf-8"), "定稿保留")

    def test_existing_project_keeps_its_bible(self):
        original = self.root / "已有剧本.md"
        original.write_text("第一幕", encoding="utf-8")
        self.call(INIT, "--dir", ".")
        self.assertFalse((self.root / "STORY.md").exists())
        self.assertEqual(original.read_text(encoding="utf-8"), "第一幕")

    def test_usable_ranges_and_explicit_approval(self):
        self.call(INDEX, "--file", "A.mp4", "--usable", "3", "5", "--usable", "0.5", "2.2",
                  "--issue", "接触穿模", "--tags", "门厅,开关")
        row, = json.loads(self.call(INDEX, "--search", "开关"))
        self.assertEqual(row["status"], "previs")
        self.assertEqual(row["usable_seconds"], [[0.5, 2.2], [3.0, 5.0]])
        self.call(INDEX, "--file", "A.mp4", "--status", "approved", "--issue", "")
        self.call(INDEX, "--file", "A.mp4", "--summary", "新备注")
        after, = json.loads(self.call(INDEX, "--search", "新备注"))
        self.assertEqual(after["status"], "approved")
        self.assertEqual(after["issue"], "")
        for name in ["tags", "usable_seconds"]:
            self.assertEqual(after[name], row[name])

    def test_old_index_keeps_custom_data(self):
        item = dict(file="B.mp4", status="archived", tags=["door"], external={"take": 5})
        self.db.write_text(json.dumps({"assets": [item], "project": "test"}), encoding="utf-8")
        self.call(INDEX, "--file", "B.mp4", "--summary", "备用")
        db = json.loads(self.db.read_text(encoding="utf-8"))
        self.assertEqual(db["project"], "test")
        self.assertEqual(len(db["assets"]), 1)
        for name, value in item.items():
            self.assertEqual(db["assets"][0][name], value)

    def test_invalid_times_leave_file_intact(self):
        self.call(INDEX, "--file", "A.mp4")
        before = self.db.read_bytes()
        for start, end in (("-1", "2"), ("1", "1"), ("3", "2"), ("0", "inf"), ("nan", "2")):
            self.call(INDEX, "--file", "A.mp4", "--usable", start, end, error=True)
            self.assertEqual(before, self.db.read_bytes())


if __name__ == "__main__":
    unittest.main()
