"""Exercise archive selection without a GPU, source projects or Nothing."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from package import generated


class GeneratedFilesTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_passenger_rejects_stray_drafts(self):
        folder = self.root / "film/reviews"
        folder.mkdir(parents=True)
        (folder / "draft.png").write_bytes(b"private")
        with self.assertRaisesRegex(ValueError, "Unexpected file"):
            list(generated("film-stellar-parallax/passenger-04", self.root, {}))

    def test_tom_tom_requires_exactly_the_selected_scenes(self):
        selected = lambda: list(generated("film-tom-tom", self.root, {}))
        (self.root / "composition.timeline").write_text("[0,1) V1 scenes/title-0001.nothing")
        (self.root / "thumbnail.nothing").write_text('<sequence href="scenes/cover.nothing" />')
        folder = self.root / "scenes"
        folder.mkdir()
        for name in ["stock.png", "flare.png", "gouache.png", "night.png", "title-0001.nothing"]:
            (folder / name).touch()
        with self.assertRaisesRegex(ValueError, "Missing generated files"):
            selected()
        (folder / "cover.nothing").touch()
        self.assertEqual(len(selected()), 8)
        (folder / "draft.nothing").touch()
        with self.assertRaisesRegex(ValueError, "Unexpected file"):
            selected()

    def test_generated_folder_cannot_be_a_link(self):
        (self.root / "film").symlink_to(self.root, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "Missing generated folder"):
            list(generated("film-stellar-parallax/passenger-04", self.root, {}))
