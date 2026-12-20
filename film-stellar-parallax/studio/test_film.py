"""Registration checks for the camera moves, measurement and edit."""

from math import dist
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from nothing.edit import controls

from . import angle, beats, cut, passenger, ruler, subtitles, telescope
from .camera import Aisle, Curve, VISIBLE, WRIST

ROOT = Path(__file__).resolve().parent.parent


class CameraTest(unittest.TestCase):
    def test_guides_are_preview_only(self):
        live = passenger.build(ROOT)
        take = passenger.build(ROOT, guides=True)
        guide = "art/construction.nothing"
        self.assertNotIn(guide, live)
        self.assertNotIn(guide.encode(), live["one-row-back.nothing"])
        self.assertIn(guide.encode(), take["one-row-back.nothing"])
        self.assertIn(b"<skin", take[guide])
        for scene in ("art/shoulder.nothing", "art/inside-hand.nothing"):
            self.assertEqual(live[scene], take[scene])

    def test_wool_meets_the_cuff(self):
        """Check the sparse SDK tracks, including the frames between keys."""
        for pose in (passenger.Pose(), passenger.Pose(0, 0, 0), passenger.Pose(1, 1, 1)):
            with self.subTest(pose=pose):
                camera = Aisle(ROOT, passenger.wrist_beats(pose))
                coat = ET.fromstring(passenger.coat(ROOT, camera, pose).freeze().ncf())
                cuff = coat.find('.//group[@id="wrist-line"]')
                x, y, angle, sx, sy = [Curve.read(cuff, field) for field in
                                      ("translate-x", "translate-y", "rotate", "scale-x", "scale-y")]
                for start, stop in VISIBLE:
                    for f in range(start, stop + 1):
                        tx, ty, zoom = camera.seat(f)
                        anchor = tx + zoom*(WRIST[0] + x(f)), ty + zoom*(WRIST[1] + y(f))
                        self.assertLess(dist(anchor, camera.project(f)[:2]), .35, f)
                        _, _, rot, width, length = camera.bind(f)
                        self.assertLess(abs(angle(f) - rot), .061, f)
                        self.assertLess(abs(sx(f) - width), .00151, f)
                        self.assertLess(abs(sy(f) - length), .00091, f)

    def test_head_and_sweater_share_a_performance(self):
        head = controls(ROOT / "art/lean.nothing")
        sweater = controls(ROOT / "art/shoulder.nothing")
        self.assertEqual(head.fps, sweater.fps)
        for name in ("tilt", "lean", "nightfall", "passing-lamp"):
            self.assertEqual(head.parameters[name], sweater.parameters[name])
        self.assertTrue(all(sweater.parameters[name].keyed for name in
                            ("tuck", "drop", "roll-forward")))

    def test_fingernail_across_each_cut(self):
        camera = Aisle(ROOT, passenger.wrist_beats(passenger.Pose()))
        eye = ET.parse(ROOT / "through-my-eyes.nothing")
        thumb = eye.find('.//group[@id="thumb-at-the-window"]')
        across = Curve.read(eye.find("camera"), "position-x")
        x, y = (Curve.read(thumb, "translate-"+axis) for axis in "xy")
        for f in (beats.NEAR, beats.BACK, beats.CLOSE):
            # At these cuts the hand is 300 mm from the eye. The near group
            # converts fifths of a millimetre into picture pixels at that depth.
            px, py, pz = (curve(f) for curve in camera.hand)
            self.assertAlmostEqual(pz, -300)
            self.assertEqual([curve(f) for curve in camera.camera], [across(f), 0, 0])
            scale = camera.focal / -pz
            self.assertAlmostEqual(camera.center[0] + px*scale, x(f), delta=.5)
            self.assertAlmostEqual(camera.center[1] + py*scale, y(f), delta=.5)

    def test_ruler_uses_the_eye_spacing(self):
        eye = ET.parse(ROOT / "through-my-eyes.nothing")
        across = Curve.read(eye.find("camera"), "position-x")
        depth = Curve.read(eye.find("plane[last()]"), "translate-z")
        span = across(779) - across(763)
        self.assertEqual(-depth(779) / span, ruler.REACH / ruler.GAP)
        self.assertEqual(-depth(993), 200)
        self.assertEqual(across(993) - across(979), span)


class TelescopeTest(unittest.TestCase):
    def test_yearly_loop_and_drift(self):
        path = dict(telescope.travel())
        for i, frame in enumerate(telescope.SEASONS):
            self.assertAlmostEqual(path[frame], i / telescope.YEARS, places=6)
            self.assertAlmostEqual(telescope.position(i)[0] - telescope.position(0)[0],
                                   i * telescope.DRIFT)
            self.assertLess(dist(telescope.position(i, removed=1),
                                 telescope.position(0, removed=1)), 1e-8)

    def test_triangle_picks_up_the_last_observation(self):
        dx, dy = telescope.position(telescope.YEARS, telescope.SUBTRACT, telescope.ENLARGE)
        self.assertAlmostEqual(angle.STAR_X[0][1], telescope.CENTRE[0] + dx)
        self.assertAlmostEqual(angle.HORIZON, telescope.CENTRE[1] + dy)


class EditTest(unittest.TestCase):
    def test_shared_reading(self):
        film = cut.edit(captions=False, voice="sound/voice.m4a")
        self.assertEqual(film.duration, cut.END)
        ending = film.excerpt(start=cut.WINDOW, duration=cut.END - cut.WINDOW)
        files = film.files(timelines={"across-the-lake": ending})
        self.assertIn(b"track V5 off", files["composition.timeline"])
        self.assertIn(b"A2 ../sound/voice.m4a in 3360", files["across-the-lake/composition.timeline"])
        spoken = " ".join(line for _, _, line in subtitles.cues(ROOT))
        lines = (ROOT / "narrator.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual(spoken, " ".join(" ".join(s.split()) for s in lines if s and not s.startswith("# ")))
