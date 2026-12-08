"""Check input identity/path handling with synthetic files, never game bytes."""

import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
stage_config = runpy.run_path(str(ROOT / "scripts/stage-launcher.py"))["stage_config"]


class StagingTests(unittest.TestCase):
    def setUp(self):
        output = ROOT / "out"
        output.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="launcher-test-", dir=output)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        assert self.root.is_relative_to(output.resolve())
        self.input = self.root / "input's ü.gba"
        self.input.write_bytes(b"synthetic launcher path fixture, not a ROM")
        self.config = self.root / "game.toml"
        self.config.write_text(
            "[rom]\npath=" + json.dumps(self.input.name, ensure_ascii=False) +
            '\nsha1="' + hashlib.sha1(self.input.read_bytes()).hexdigest() +
            '"\n[save]\npath="progress.sav"\n[video]\ninteger_scale=true\n', encoding="utf-8")
        self.folder = self.root / "nested output" / "player"
        self.folder.mkdir(parents=True)
        self.output = self.folder / "game.toml"

    def test_rebased_paths_and_settings(self):
        import tomllib
        stage_config(self.config, self.output)
        data = tomllib.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual((self.folder / data["rom"]["path"]).resolve(), self.input)
        self.assertEqual((self.folder / data["save"]["path"]).resolve(), self.root / "progress.sav")
        self.assertTrue(data["video"]["integer_scale"])

    def test_wrong_input_rejected_without_output(self):
        self.input.write_bytes(b"different fixture")
        with self.assertRaisesRegex(ValueError, "ROM identity mismatch"):
            stage_config(self.config, self.output)
        self.assertFalse(self.output.exists())

    def test_source_and_input_untouched(self):
        before = (self.config.read_bytes(), self.input.read_bytes())
        stage_config(self.config, self.output)
        self.assertEqual(before, (self.config.read_bytes(), self.input.read_bytes()))
        self.assertFalse((self.folder / self.input.name).exists())


if __name__ == "__main__":
    unittest.main()
