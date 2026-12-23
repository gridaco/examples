"""Registration checks for the camera moves, measurement and edit."""

from math import cos, dist, pi, radians, sin, tau
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from nothing.edit import controls

from . import angle, beats, cut, orbit, passenger, ruler, subtitles, telescope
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

    def test_orbit_trail_follows_earth(self):
        """Sample the generated tracks between keys, including both camera turns."""
        scene = ET.parse(ROOT / "the-ruler.nothing")
        ring = scene.find('.//group[@id="projected-orbit"]')
        trail = ring.find('.//group[@id="halfway-round"]')
        earth = scene.find('.//group[@id="six-month-journey"]')
        cx, sx, sy = [Curve.read(ring, a) for a in ("translate-x", "scale-x", "scale-y")]
        rotation = Curve.read(trail, "rotate")
        end = Curve.read(trail.find(".//trim"), "end")
        x, y = [Curve.read(earth, "translate-"+axis) for axis in "xy"]
        for f in range(orbit.LEAVE, orbit.LAND + 1):
            a = tau*end(f) - radians(rotation(f))
            tip = cx(f) - ruler.R*sx(f)*sin(a), -ruler.R*sy(f)*cos(a)
            self.assertLess(dist(tip, (x(f), y(f))), .5, f)
        self.assertEqual((x(orbit.LEAVE), y(orbit.LEAVE)), (0, -ruler.R))
        land = orbit.View(orbit.LAND)
        past = scene.find('.//group[@id="first-view"]')
        self.assertAlmostEqual(land.phase, pi)
        self.assertAlmostEqual(end(orbit.LAND), land.travel, places=6)
        self.assertEqual(x(orbit.LAND), 0)
        self.assertAlmostEqual(y(orbit.LAND), ruler.R*land.radius)
        self.assertGreater(y(orbit.LAND), 2*ruler.R)
        self.assertEqual(Curve.read(past, "translate-y")(orbit.LAND), -y(orbit.LAND))

    def test_diagram_settles_after_the_transit_and_holds_for_both_bearings(self):
        shot = ET.parse(ROOT / "the-ruler.nothing").find('.//group[@id="hand-to-orbit"]')
        pan = Curve.read(shot, "translate-y")
        self.assertEqual(pan(orbit.MID), 0)
        self.assertEqual(pan(orbit.PULLBACK), 0)
        for f in range(orbit.LAND, ruler.LOOK + 1):
            self.assertEqual(pan(f), ruler.COMPARISON_DROP, f)

    def test_vega_follows_the_pan_and_meets_both_sightlines(self):
        scene = ET.parse(ROOT / "the-ruler.nothing")
        target = scene.find('.//group[@id="the-same-point"]')
        self.assertEqual(float(target.get("translate-x")), ruler.REACH)
        star = target.find('group[@id="distant-vega"]')
        for drawing in ("vega", "vega-name"):
            self.assertIsNotNone(star.find(f'.//sequence[@href="art/{drawing}.nothing"]'))
        sun = scene.find('.//group[@id="over-the-orbit"]')
        x, y = [Curve.read(star, "translate-"+axis) for axis in "xy"]
        pan = Curve.read(sun, "translate-x")
        for f in range(orbit.LEAVE, orbit.LAND + 1):
            self.assertAlmostEqual(x(f), pan(f)/3, delta=.5)
        self.assertEqual((x(orbit.LEAVE), y(orbit.LEAVE)), (0, 0))
        self.assertEqual((x(orbit.LAND), y(orbit.LAND)), (x(ruler.LOOK), y(ruler.LOOK)))
        angle = radians(ruler.TILT)
        for side, name in [(-1, "first-bearing"), (1, "second-bearing")]:
            line = star.find(f'group[@id="{name}"]/shape/line')
            u, v = [Curve.read(line, a) for a in ("x1", "y1")]
            for f in range(u.frames[1], ruler.LOOK + 1):
                ex, ey = orbit.View(f).observer(ruler.R, side)
                dx, dy = ex - ruler.REACH - x(f), ey - y(f)
                aim = dx*cos(angle) - dy*sin(angle), dx*sin(angle) + dy*cos(angle)
                self.assertLess(dist((u(f), v(f)), aim), .5, (name, f))

    def test_months_divide_the_orbit_evenly_in_space(self):
        scene = ET.parse(ROOT / "the-ruler.nothing")
        for month in range(1, 6):
            tick = scene.find(f'.//group[@id="month-{month}"]')
            x, y = [Curve.read(tick, "translate-"+a) for a in "xy"]
            opacity = Curve.read(tick, "opacity")
            phase = month*pi/6
            for f in range(orbit.START, orbit.LAND + 1):
                view = orbit.View(f)
                px, py, _ = view.project(phase)
                self.assertLess(dist((x(f), y(f)), (ruler.R*px, ruler.R*py)), .23, (month, f))
                # Compare visibility at the 8-bit output precision.
                if view.phase < phase-.05:
                    self.assertEqual(round(255*opacity(f)), 0)
                if view.phase > phase+.05:
                    self.assertEqual(round(255*opacity(f)), 255)

    def test_earth_axis_and_city_lights_stay_registered(self):
        scene = ET.parse(ROOT / "the-ruler.nothing")

        def rotation(name):
            return Curve.read(scene.find(f'.//group[@id="{name}"]'), "rotate")

        roll = rotation("over-the-orbit")
        facing = rotation("six-month-journey")
        atlantic = rotation("atlantic")
        lights = rotation("coastal-lights")
        for f in range(orbit.LEAVE, orbit.LAND + 1):
            self.assertEqual(atlantic(f), lights(f))
            north = ruler.TILT + roll(f) + facing(f) + atlantic(f)
            self.assertAlmostEqual(north, orbit.NORTH, delta=.13, msg=f)


class SunTest(unittest.TestCase):
    def test_prints_change_without_blank_or_double_exposures(self):
        scene = ET.parse(ROOT / "art/sun.nothing")
        surface = scene.find('.//group[@id="photosphere"]')
        cels = [Curve.read(node, "opacity") for node in surface.findall("group")
                if node.get("id", "").startswith("impression-")]
        self.assertEqual(len(cels), 4)
        end = cels[0].frames[-1]
        for f in range(end+1):
            levels = [cel(f) for cel in cels]
            self.assertEqual(sorted(levels), [0, 0, 0, 1], f)
        for cel in cels:
            self.assertEqual(cel(0), cel(end))
            self.assertEqual(cel(0), cel(1))
            self.assertIn(1, [cel(f) for f in range(end)])

    def test_corona_exposes_one_drawing_with_each_surface_print(self):
        surface = ET.parse(ROOT / "art/sun.nothing").find('.//group[@id="impression-0"]')
        frames = [int(k.get("frame")) for k in surface.findall("animate/key")]
        self.assertEqual((frames[0], frames[-1]), (0, 48))
        self.assertEqual({b-a for a, b in zip(frames, frames[1:])}, {2, 3})
        marks = ET.parse(ROOT / "art/corona.nothing").find('.//group[@id="dry-brush"]')
        cels = [Curve.read(node, "opacity") for node in marks.findall("group")]
        self.assertEqual(len(cels), len(frames)-1)
        for i, (start, end) in enumerate(zip(frames, frames[1:])):
            for f in range(start, end):
                self.assertEqual([c(f) for c in cels], [int(j == i) for j in range(len(cels))], f)
        self.assertEqual([c(48) for c in cels], [c(0) for c in cels])

    def test_pigment_changes_on_fixed_curves(self):
        marks = ET.parse(ROOT / "art/corona.nothing").findall('.//group[@id="dry-brush"]/group')
        strokes = [cel.findall("group") for cel in marks]
        self.assertTrue(strokes[0])
        for poses in zip(*strokes, strict=True):
            self.assertEqual(len({p.get("rotate") for p in poses}), 1)
            self.assertEqual(len({p.find("shape/path").get("d") for p in poses}), 1)
            tips = {p.find("shape/stroke/brush").get("href") for p in poses}
            self.assertEqual(len(tips), len(marks))

    def test_glow_uses_the_same_paint_at_the_same_time(self):
        sun = ET.parse(ROOT / "art/sun.nothing").find('.//group[@id="sun"]')
        self.assertIsNone(sun.find("animate"))
        glow, paint = sun.findall('sequence[@href="corona.nothing"]')
        for key in ("begin", "dur", "source-start", "translate-x", "translate-y"):
            self.assertEqual(glow.get(key), paint.get(key))
        self.assertEqual(glow.get("blend-mode"), "screen")
        self.assertGreater(float(glow.find("filter/blur").get("sigma")), 0)
        self.assertIsNone(paint.find("filter"))


class TelescopeTest(unittest.TestCase):
    def test_eyepiece_tracks_vega_during_the_push(self):
        shot = ET.parse(ROOT / "the-ruler.nothing").find('.//group[@id="hand-to-orbit"]')
        lens = ET.parse(ROOT / "telescope.nothing").find('.//group[@id="the-eyepiece"]')
        for axis, p in zip("xy", ruler.vega(ruler.LOOK)):
            pan = Curve.read(shot, "translate-"+axis)
            zoom = Curve.read(shot, "scale-"+axis)
            centre = Curve.read(lens, "translate-"+axis)
            for f in range(cut.LENS_READY + 1):
                t = ruler.LOOK + f
                self.assertAlmostEqual(pan(t) + zoom(t)*p, centre(f), delta=.001, msg=f)

    def test_two_observations_before_the_trail(self):
        drawing = ET.parse(ROOT / "telescope.nothing").find('.//group[@id="positions"]')
        tip = Curve.read(drawing.find('.//group[@along]'), "along")
        trail = Curve.read(drawing.find(".//trim"), "end")
        dates = Curve.read(drawing.find('.//group[@id="same-six-months"]'), "opacity")
        self.assertEqual(tip(telescope.SECOND_DATE-1), 0)
        self.assertEqual(trail(telescope.CONNECT), 0)
        self.assertEqual(dates(telescope.CONNECT), 0)
        second = trail(telescope.HALF_YEAR)
        self.assertGreater(second, 0)
        for f in range(telescope.SECOND_DATE, telescope.HALF_YEAR):
            self.assertEqual(tip(f), second)
        for f in range(telescope.HALF_YEAR, telescope.SEASONS[-1] + 1):
            self.assertEqual(tip(f), trail(f))

    def test_glass_settles_before_first_observation(self):
        scene = ET.parse(ROOT / "telescope.nothing")
        mount = scene.find('.//group[@id="eyepiece-mount"]')
        glass = mount.find('group[@id="glass"]')
        self.assertIsNotNone(glass.find('group[@id="far-lights"]'))
        for node, axis, fixed in [(mount, "rotate", 0), (mount, "scale-x", 1),
                                  (mount, "scale-y", 1), (glass, "scale-x", 1)]:
            track = Curve.read(node, axis)
            self.assertLessEqual(track.frames[-1], telescope.SEASONS[0])
            self.assertEqual(track(telescope.SEASONS[0]), fixed)

    def test_earths_land_on_the_sightlines(self):
        scene = ET.parse(ROOT / "parallax.nothing")
        lines = scene.findall('.//group[@id="two-lines"]/shape/line')
        for name, line in zip(("first-winter", "opposite-side"), lines, strict=True):
            earth = scene.find(f'.//group[@id="{name}"]')
            y = Curve.read(earth, "translate-y")
            self.assertLessEqual(y.frames[-1], angle.LAND)
            self.assertEqual(angle.HORIZON + y(angle.LAND), Curve.read(line, "y1")(angle.LAND))
            self.assertEqual(Curve.read(earth, "scale-x")(angle.LAND), 1.18)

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
    def test_logo_starts_as_vega_fades_out(self):
        lake = ET.parse(ROOT / "one-window.nothing")
        fade = Curve.read(lake.find('.//group[@id="the-last-light"]'), "opacity")
        start = cut.LOGO_START - cut.LAKE
        self.assertLess(fade(start - 1), 1)
        self.assertEqual(fade(start), 1)

    def test_nested_logo_closes_both_cuts(self):
        files = cut.build(ROOT)
        for path, row in (
            ("composition.timeline", b"[4024,4119) V1 grida-logo-motion"),
            ("across-the-lake/composition.timeline", b"[664,759) V1 ../grida-logo-motion"),
        ):
            self.assertEqual(files[path].splitlines()[-1], row)
            self.assertNotIn(b"made-with-grida.nothing", files[path])

    def test_score_follows_the_window(self):
        files = cut.build(ROOT)
        self.assertIn(b"[0,4032) A5 sound/score.opus", files["composition.timeline"])
        self.assertIn(b"[0,672) A5 ../sound/score.opus in 3360",
                      files["across-the-lake/composition.timeline"])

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
