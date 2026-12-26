"""Draw the turn and jump sheets beside the edit, without rebuilding the city."""

import argparse
import math
from pathlib import Path

from typesetting import set_line
from mouse_angles import wire_runner
from mouse_cast import rat
from cutouts import place
from drawing import n, paint
from lettering import TITLE as FEATURE_TITLE
from mouse_master import copy_paints
from rat_motion import MOON
from listening import curious, stand
from transitions import ease


def rooftop(folder):
    """Review the actual opening keys at a common scale, without the camera."""
    from avenue import sign_poses
    from lookout import GO
    from rat_motion import LEDGE

    scene = n.Scene(1920,1080,fps=24)
    scene.rect(at=(960,540),width=1920,height=1080,fill="#FFE0A0FF")
    pen = "#69333CFF"
    set_line(scene, f"{FEATURE_TITLE.upper()} / ROOFTOP", (960,65), font="Futura",
             size=23, tracking=5, weight=700, fill=pen)
    scale = 2.91
    for x,y,f in [(330,425,26),(1020,425,46),(1650,425,61),
                  (402,906,129),(1042,824,137),(1682,902,151)]:
        pose = place(scene,(x+61*scale,y),0,scale,scale)
        if f < GO:
            curious(pose,f)
        else:
            # The fall is shown broadside to isolate the spine and contacts.
            rat(pose,f,pace=0,poses=sign_poses(f) if f >= LEDGE.land-4 else None)
        label = 498 if f < GO else 1005
        set_line(scene, f"{f:03d}",(x,label),font="Futura",size=17,
                 tracking=2,weight=500,fill=pen)
    (folder/"rooftop.nothing").write_bytes(scene.freeze().ncf())


def sheet(folder, turn):
    scene = n.Scene(1920, 1080, fps=24)
    scene.rect(at=(960, 540), width=1920, height=1080, fill="#FFDF9CFF")
    pen = "#69333CFF"
    caption = "01 / TURN IN DEGREES" if turn else "02 / CLEARING THE POST"
    set_line(scene, caption, (955, 56), font="Futura", size=23, tracking=5, weight=700, fill=pen)
    frames = [764, 766, 767, 768, 769, 771, 773, 776, 778, 780, 783, 784, 785, 786, 788, 790]
    for i in range(16):
        x, y = 240 + 480 * (i % 4), 244 + 241 * (i // 4)
        f = 716 if turn else frames[i]
        yaw = math.tau * i / 16 if turn else math.pi
        label = f"{22.5*i:g}" if turn else str(f)
        set_line(scene, label, (x, y+60), font="Futura", size=16, tracking=2, weight=500, fill=pen)
        if not turn:
            y -= 32 * MOON.arc(f)
        pose = place(scene, (x + 156 * math.cos(yaw), y), 0, 2.06, 2.06)
        pitch = .18 * min(1, abs(math.sin(yaw)) * 2.5) if turn else 0
        wire_runner(pose, f, yaw=yaw, pitch=pitch, slope=0, wire=True)
    name = "turn" if turn else "vault"
    (folder / f"{name}.nothing").write_bytes(scene.freeze().ncf())


def standing(folder):
    scene = n.Scene(1920, 1080, fps=24)
    scene.rect(at=(960,540),width=1920,height=1080,fill="#FFDF9CFF")
    set_line(scene, "03 / LISTENING", (960,60), font="Futura", size=24,
             tracking=5, weight=700, fill="#69333CFF")
    for i in range(16):
        a = i*math.tau/16
        x, y = 232+(i%4)*472, 292+239*(i//4)
        set_line(scene, f"{22.5*i:g}", (x,y+30), font="Futura", size=15,
                 tracking=2, weight=500, fill="#69333CFF")
        pose = place(scene,(x+126+51*math.cos(a),y),0,2.04,2.04)
        stand(pose,52,1,a,a,look=-9)
    (folder/"listening.nothing").write_bytes(scene.freeze().ncf())


def turntable(folder):
    """Inspect the same pose on either side of both end-on views."""
    from nothing.timeline import Timeline
    track = Timeline(1920,1080,fps=24,name=f"{FEATURE_TITLE} · Listening")
    for i in range(120):
        scene = n.Scene(1920,1080,fps=24)
        scene.path("M-1 -1 H1921 V1081 H-1 Z", fill=paint.radial((934,486),1192,[
            (0,"#FFE3A2FF"),(.67,"#FAB76BFF"),(1,"#DB6350FF")]))
        angle = i*math.tau/120
        # The shadow follows the length of the body along the ground.
        cast = place(scene,(960,896),0,1,.13)
        cast.circle(at=(0,0),r=290,fill=paint.radial((0,0),290,[
            (0,"#831A27A8"),(1,"#CB593600")]))
        pose = place(scene,(960+61*7.65+74*math.cos(angle),896),0,7.65,7.65)
        stand(pose, i+72, 1, angle, angle, look=-11, pitch=.10,
              breath=1.1*math.sin(4*angle),flick=15*ease(1-abs(i-36)/5))
        path=f"stance-{i:03d}.nothing"
        (folder/path).write_bytes(scene.freeze().ncf())
        track.place(path,start=i,duration=1)
    (folder/"composition.timeline").write_bytes(track.index())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    folder = parser.parse_args().output
    folder.mkdir(parents=True, exist_ok=False)
    copy_paints(folder)
    rooftop(folder)
    sheet(folder, True)
    sheet(folder, False)
    standing(folder)
    turntable(folder)
