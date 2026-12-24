import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("recompl_linux", Path(__file__).with_name("recompl-linux.py"))
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class LinuxBridgeTests(unittest.TestCase):
    def test_play_uses_launcher_settings(self):
        with tempfile.TemporaryDirectory() as temporary:
            data = Path(temporary).resolve()
            player = data / "cache/build/TheSimsBustinAgain"
            player.parent.mkdir(parents=True)
            player.touch()
            (data / "prepared-player.txt").write_text(str(player), encoding="utf-8")
            (data / "config.ini").write_text("[Launcher]\nscale=5\nvolume=40\nfullscreen=1\n", encoding="utf-8")
            with patch.dict(launcher.os.environ, {"RL_SESSION": "/tmp/sims-fake-launcher.sock"}), \
                    patch.object(launcher.os, "execve") as execute:
                launcher.play(data)
            _, args, env = execute.call_args.args
            self.assertIn("--fullscreen=1", args)
            self.assertEqual(args[args.index("--scale") + 1], "5")
            self.assertEqual(args[args.index("--volume") + 1], "40")
            self.assertEqual(env["SIMS_DATA_DIRECTORY"], str(data))
            self.assertEqual(env["RL_SESSION"], "/tmp/sims-fake-launcher.sock")

    def test_rejects_player_outside_cache(self):
        with tempfile.TemporaryDirectory() as temporary:
            data = Path(temporary).resolve()
            player = data / "other"
            player.touch()
            (data / "prepared-player.txt").write_text(str(player), encoding="utf-8")
            with self.assertRaises(RuntimeError):
                launcher.play(data)


if __name__ == "__main__":
    unittest.main()
