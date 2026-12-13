"""Exercise the same helper commands Dolphin launches, without opening dialogs."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SourceSelectionTest(unittest.TestCase):
    def setUp(self):
        runtime = tempfile.TemporaryDirectory()
        self.addCleanup(runtime.cleanup)
        self.root = Path(runtime.name)
        (self.root / "kdialog").symlink_to("/usr/bin/true")
        self.source = self.root / "original.txt"
        self.source.touch()
        self.destination = self.root / "destination"
        self.destination.mkdir()

    def invoke(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("dolphin-link.py")), *args],
            env=dict(os.environ, XDG_RUNTIME_DIR=str(self.root), PATH=str(self.root)),
            stderr=subprocess.PIPE,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertEqual(result.stderr, b"")

    def test_failed_pick_prevents_reuse_of_previous_source(self):
        symlink = self.root / "alias"
        symlink.symlink_to(self.source)
        for index, args in enumerate([(symlink,), (self.root / "missing",), ("relative",), ()]):
            with self.subTest(args=args):
                destination = self.destination / str(index)
                destination.mkdir()
                self.invoke("pick", self.source)
                self.invoke("pick", *args, expected=1)
                for action in ("hardlink", "symlink"):
                    self.invoke(action, destination, expected=1)
                self.assertEqual(list(destination.iterdir()), [])

    def test_link_failure_keeps_a_valid_pick_for_retry(self):
        self.invoke("pick", self.source)
        self.invoke("hardlink", self.root, expected=1)  # Name already exists.
        self.invoke("hardlink", self.destination)
        link = self.destination / self.source.name
        self.assertFalse(link.is_symlink())
        self.assertTrue(link.samefile(self.source))
