"""Validate the real licensed icon's alpha topology and offline conversion."""
from pathlib import Path
import struct
import tempfile
import unittest
from svg_icon import contour, rasterize

ROOT = Path(__file__).resolve().parents[1]


class IconTests(unittest.TestCase):
    def test_bad_path_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            contour("M0 0 L1 1")

    def test_real_icon_alpha_and_determinism(self):
        output = ROOT / "out"
        output.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="icon-test-", dir=output) as temp:
            folder = Path(temp).resolve()
            self.assertTrue(folder.is_relative_to(output.resolve()))
            a, b = folder / "a.tga", folder / "b.tga"
            source = ROOT / "assets/launcher/github.svg"
            rasterize(source, a)
            rasterize(source, b)
            data = a.read_bytes()
            self.assertEqual(data, b.read_bytes())
            self.assertEqual(struct.unpack_from("<HH", data, 12), (64, 64))
            self.assertEqual(data[16:18], bytes((32, 0x28)))
            self.assertEqual(len(data), 18 + 64*64*4)
            alpha = data[21::4]
            self.assertEqual(alpha[0], 0)  # transparent outside circle
            self.assertEqual(alpha[32*64+6], 255)  # filled circle rim
            self.assertEqual(alpha[24*64+32], 0)  # cut-out cat head
            self.assertTrue(any(0 < value < 255 for value in alpha))


if __name__ == "__main__":
    unittest.main()
