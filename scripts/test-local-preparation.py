"""Synthetic safety/identity/cache tests; no retail bytes or fake game runtime."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("preparation", ROOT / "scripts/prepare-local.py")
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)


class PreparationTests(unittest.TestCase):
    def setUp(self):
        output = ROOT / "out"
        output.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=output, prefix="prep-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.assertTrue(self.root.is_relative_to(output.resolve()))

    def test_wrong_rom_rejected_before_output(self):
        rom = self.root / "not a ROM.gba"
        rom.write_bytes(b"synthetic wrong input")
        with self.assertRaisesRegex(ValueError, "ROM not supported"):
            prep.prepare(self.root / "missing bundle", rom, self.root / "data")
        self.assertFalse((self.root / "data").exists())

    def test_recipe_change_has_different_identity(self):
        a = {"rom_sha1": prep.ROM_SHA1, "source": "revision a"}
        b = dict(a, source="revision b")
        self.assertNotEqual(prep.cache_key(a), prep.cache_key(b))
        self.assertEqual(prep.cache_key(a), prep.cache_key(dict(reversed(list(a.items())))))

    def test_incomplete_or_corrupt_cache_is_not_ready(self):
        folder = self.root / "cache"
        build = folder / "build"
        build.mkdir(parents=True)
        self.assertIsNone(prep.cached_player(folder, "key"))
        for name in prep.ARTIFACTS:
            (build / name).write_bytes(b"synthetic cache artifact: " + name.encode())
        prep.atomic_json(folder / "ready.json", {"key": "key", "artifacts":
                         {name: prep.digest(build / name) for name in prep.ARTIFACTS}})
        self.assertEqual(prep.cached_player(folder, "key"), build / prep.ARTIFACTS[0])
        self.assertIsNone(prep.cached_player(folder, "different recipe"))
        (build / "SDL2.dll").write_bytes(b"corrupt artifact")
        self.assertIsNone(prep.cached_player(folder, "key"))

    def test_second_builder_is_rejected(self):
        with prep.build_lock(self.root / "lock"):
            with self.assertRaisesRegex(RuntimeError, "Another launcher"):
                with prep.build_lock(self.root / "lock"):
                    self.fail("Concurrent build entered")
        with prep.build_lock(self.root / "lock"):
            pass

    def test_selected_rom_overrides_developer_path(self):
        stage_spec = importlib.util.spec_from_file_location("stage", ROOT / "scripts/stage-launcher.py")
        stage = importlib.util.module_from_spec(stage_spec)
        stage_spec.loader.exec_module(stage)
        rom = self.root / "gekozen 'é.gba"
        rom.write_bytes(b"synthetic validated staging input")
        source = self.root / "game.toml"
        source.write_text('[rom]\npath="missing-developer-input.gba"\nsha1="' +
                          hashlib.sha1(rom.read_bytes()).hexdigest() + '"\n', encoding="utf-8")
        output = self.root / "staged.toml"
        before = rom.read_bytes()
        stage.stage_config(source, output, rom)
        import tomllib
        self.assertEqual(Path(tomllib.loads(output.read_text(encoding="utf-8"))["rom"]["path"]), rom)
        self.assertEqual(rom.read_bytes(), before)

    def test_artwork_guard_runs_before_staging_mutations(self):
        package_spec = importlib.util.spec_from_file_location("package", ROOT / "scripts/stage-local-bundle.py")
        package = importlib.util.module_from_spec(package_spec)
        package_spec.loader.exec_module(package)
        folder = self.root / "bundle"
        art = folder / "assets/img/boxart.tga"
        art.parent.mkdir(parents=True)
        art.write_bytes(b"synthetic private asset fixture")
        with patch.object(sys, "argv", ["stage", "--output", str(folder)]):
            with self.assertRaisesRegex(ValueError, "private artwork"):
                package.main()
        self.assertFalse((folder / "payload").exists())
        self.assertFalse((folder / "tools").exists())


if __name__ == "__main__":
    unittest.main()
