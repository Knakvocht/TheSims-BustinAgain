"""Synthetic checks for source-publication rejection rules; no game inputs."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('audit', Path(__file__).with_name('audit-publication.py'))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PublicationTests(unittest.TestCase):
    def test_screenshots_match_approved_bytes(self):
        for name in ('docs/screenshots/launcher.png', 'docs/screenshots/title-screen.png',
                     'docs/screenshots/farm-gameplay.jpg', 'docs/screenshots/barn-gameplay.jpg',
                     'docs/screenshots/launcher-current.jpg'):
            with self.subTest(name=name):
                content = (audit.ROOT / name).read_bytes()
                self.assertIsNone(audit.path_issue(name))
                self.assertEqual(audit.content_issues(content, name), [])
                self.assertIn('unapproved artwork bytes', audit.content_issues(content + b'x', name))

    def test_only_exact_authorized_cover_is_permitted(self):
        name = 'assets/branding/bustin-again.png'
        content = (audit.ROOT / name).read_bytes()
        self.assertIsNone(audit.path_issue(name))
        self.assertEqual(audit.content_issues(content, name), [])
        self.assertIn('unapproved artwork bytes', audit.content_issues(content + b'x', name))
        self.assertIsNotNone(audit.path_issue('assets/branding/other.png'))
        self.assertIn('NUL/binary content', audit.content_issues(content, 'assets/branding/other.png'))

    def test_private_inputs_and_generated_paths(self):
        for path in ('ROM/game.gba', 'BIOS/firmware.BIN', 'out/source.cpp',
                     'userdata/config.ini', 'build-private/source.cpp',
                     'src/recompiled_001.cpp', '.env.local', 'assets/cover.png',
                     'assets/title-splash.resource'):
            with self.subTest(path=path):
                self.assertIsNotNone(audit.path_issue(path))

    def test_permitted_source_and_license_paths(self):
        for path in ('src/game_entry.cpp', 'licenses/notice.txt', 'assets/launcher/github.svg',
                     'patches/compiler.patch', '.env.example'):
            with self.subTest(path=path):
                self.assertIsNone(audit.path_issue(path))

    def test_binary_and_key_rejection(self):
        self.assertIn('NUL/binary content', audit.content_issues(b'MZ\0test'))
        self.assertIn('non-UTF8 binary content', audit.content_issues(b'\xff\xfe'))
        key = b'-----BEGIN ' + b'PRIVATE KEY-----'
        self.assertIn('private key', audit.content_issues(key))

    def test_credentials_rejected_without_printing_values(self):
        token = b'ghp_' + b'x' * 36
        self.assertEqual(audit.content_issues(token), ['GitHub token'])
        self.assertEqual(audit.content_issues(b'1579264236893245440'), [])
        self.assertEqual(audit.content_issues(b'normal UTF-8 source\n'), [])


if __name__ == '__main__':
    unittest.main()
