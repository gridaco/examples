"""Cut the ride once. The ending also plays as a standalone short."""

from pathlib import Path

from nothing.timeline import Timeline

from . import subtitles
from .beats import BACK, CLOSE, NEAR


# Set these for the two saved cuts, including any personal take on A2.
CAPTIONS = True
VOICE = None  # For a reading, use "sound/voice.m4a".
LOGO = "grida-logo-motion"

# Film frames, with the last frame of each range excluded.
PANE = 280
PANE_END = 488
OVERHEAD = 1056
TELESCOPE, LENS_READY = 2304, 36
STATION = 3072
WINDOW = 3360
LAST_CATCH = 3600
RETURN = 3768
LAKE = 3840
LOGO_START = LAKE + 184  # First fully black frame of the Vega fade.
MIX_END = 4032
END = LOGO_START + 95  # Full Grida animation at its original 24 fps.


def edit(*, captions: bool = CAPTIONS, voice: str | None = VOICE) -> Timeline:
    """Place the shots and sounds. An optional A2 take begins at film frame zero."""
    film = Timeline(1920, 1080, fps=24)

    def shot(track, scene, first, end, *, source=0):
        film.place(f"{scene}.nothing", track=track, start=first, duration=end - first,
                   source_start=source)

    # The passenger, seat and glass keep their clocks through the cuts.
    shot("V1", "outside", 0, OVERHEAD)
    for start, stop in [(0, NEAR), (BACK, CLOSE)]:
        shot("V3", "one-row-back", start, stop, source=start)
        shot("V4", "seat-back", start, stop, source=start)
    for start, stop in [(0, NEAR), (BACK, PANE), (PANE_END, CLOSE)]:
        shot("V2", "glass", start, stop, source=start)
    shot("V2", "in-the-glass", PANE, PANE_END)
    for start, stop in [(NEAR, BACK), (CLOSE, OVERHEAD)]:
        shot("V3", "through-my-eyes", start, stop, source=start)

    # Carry the blink into the overhead drawing and the orbit into the station.
    shot("V4", "switch-eyes", 600, 2016)
    shot("V1", "night", OVERHEAD, STATION)
    shot("V2", "the-ruler", OVERHEAD, TELESCOPE + LENS_READY, source=96)
    shot("V3", "lift", OVERHEAD, 1172)
    shot("V3", "telescope", TELESCOPE, 2736)
    shot("V4", "parallax", 2712, 3152)
    shot("V1", "down-the-line", STATION, WINDOW)
    shot("V3", "kilometres", 3242, 3343)

    # Look through her eyes once more, then pick up the same moving window.
    shot("V1", "this-window", WINDOW, LAST_CATCH)
    shot("V3", "light-years", 3425, 3547)
    shot("V1", "over-the-lake", LAST_CATCH, RETURN)
    shot("V2", "glass", LAST_CATCH, RETURN, source=CLOSE)
    shot("V3", "one-last-time", LAST_CATCH, RETURN)
    shot("V1", "this-window", RETURN, LAKE, source=RETURN - WINDOW)
    shot("V1", "one-window", LAKE, LOGO_START)
    film.place(LOGO, track="V1", start=LOGO_START, duration=END - LOGO_START)

    shot("V5", "captions", 0, LAKE)
    if not captions:
        film.track("V5", enabled=False)

    film.place("sound/ride.opus", track="A1", start=0, duration=LAKE)
    if voice is not None:
        film.place(voice, track="A2", start=0, duration=LAKE)
    film.place("sound/carriage.opus", track="A3", start=0, duration=1128)
    film.place("sound/viaduct.opus", track="A3", start=3036, duration=WINDOW - 3036)
    film.place("sound/window.opus", track="A3", start=WINDOW, duration=LAKE - WINDOW)
    # Let us hear the lake one second before the cut.
    film.place("sound/across.opus", track="A4", start=LAKE - 24, duration=MIX_END - LAKE + 24)
    film.place("sound/score.opus", track="A5", start=0, duration=MIX_END)
    _markers(film)
    return film


def _markers(film: Timeline) -> None:
    def cue(name, first, label, end=None):
        film.marker(name, at=first, end=end, label=label)

    cue("three-stops", 0, "One row back")
    cue("bend", 32, "The weight of the elbow")
    cue("aim", 48, "Past her shoulder", NEAR)
    cue("sleeve", 56, "The fold inside the elbow")
    cue("forward", 66, "Past her ear")
    cue("pov", NEAR, "Through my eyes")
    cue("escape", 120, "Across to the right eye", 133)
    cue("loosen", 150, "A little daylight between the fingers")
    cue("catch", 179, "Got it")
    cue("escape-again", 187, "Back to the left eye", 200)
    cue("pull-back", 206, "Back to the aisle", 234)
    cue("smile", 234, "A private joke")
    cue("blink", 237, "Chin into collar", 249)
    cue("look-up", 254, "Eyes first")
    cue("settle", 276, "The shoulder settles")
    cue("on-the-glass", 286, "Up to the glass", 344)
    cue("named", 355, "It’s called Vega")
    cue("squeeze", 394, "Both eyes nearly close", 406)
    cue("pause", 420, "One eye stays on Vega")
    cue("unguarded", 439, "She catches herself")
    cue("second-reach", 516, "The sleeve unfolds")
    cue("unfold", 528, "Shoulder leads, elbow follows")
    cue("move-in", 535, "Into the window", CLOSE)
    cue("your-turn", CLOSE, "Your turn")
    cue("wink", 632, "Close one eye")
    cue("switch", 763, "Switch eyes", 780)
    cue("again", 835, "Switch back", 852)
    cue("closer", 979, "Closer to your nose", 994)
    cue("back", 1034, "Same six centimetres", 1051)

    cue("overhead", OVERHEAD, "From above")
    cue("lift", OVERHEAD, "Follow the thumbnail", 1116)
    cue("cuff", 1066, "The hand becomes a diagram")
    cue("hidden", 1172, "Where could it be?")
    cue("one-eye", 1392, "One direction, three possibilities")
    cue("both-eyes", 1512, "Only one fits")
    cue("ruler", 1824, "Five spans to the thumb")
    cue("orbit", 2200, "Six months apart")
    cue("two-bearings", 2250, "Two views of Vega")
    cue("telescope", TELESCOPE, "Through the telescope")
    cue("drift", 2564, "Vega moves, too")
    cue("year", 2698, "One year repeats")
    cue("measure", 2748, "Vega’s parallax")
    cue("angle", 2916, "Half the angle")
    cue("rails", 3036, "The train returns")
    cue("shrink", 3058, "An orbit six centimetres across")
    cue("station", STATION, "Down the line")
    cue("bridge", 3198, "Over the viaduct")
    cue("distance", 3288, "Nearly fifty kilometres")

    cue("window", WINDOW, "Back at the window")
    cue("light-years", 3425, "The distance in the window", 3547)
    cue("last-light", LAST_CATCH, "Twenty-five years")
    cue("thumb", 3684, "And it just hit my thumb")
    cue("let-go", 3728, "There you are")
    cue("home", RETURN, "Just the train")
    cue("lake", LAKE, "Across the lake")
    cue("window-light", 3888, "One lit window")
    cue("behind", 3974, "Behind the hill")
    cue("goodnight", 3984, "Vega stays a moment longer", LOGO_START)
    cue("credit", LOGO_START, "Grida", END)


def build(root: Path, *, captions=CAPTIONS) -> dict[str, bytes]:
    film = edit(captions=captions)
    closing = film.excerpt(start=WINDOW, duration=film.duration - WINDOW)
    return film.files(
        drawings={"captions.nothing": subtitles.drawing(root)},
        timelines={"across-the-lake": closing},
    )
