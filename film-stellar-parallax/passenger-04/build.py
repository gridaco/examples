"""Paint the passenger cut as a portable, nested Nothing project."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from shutil import copyfile, copytree
from subprocess import run
import sys
from draw.paper import FILM, ROOT, STOCK
from draw import pigment, lake, acting, gesture, traveller, carriage as interior, cup, measure, finish

SCRIPTS=ROOT/"draw"
ORBIT=FILM/"orbit"


def stage():
    """Keep the logo nested and share one copy of the star, ink and brush tips."""
    FILM.mkdir(exist_ok=True)
    (ORBIT/"film").mkdir(parents=True,exist_ok=True)
    copytree(STOCK,FILM,dirs_exist_ok=True)


def textures(force):
    """Regenerate from the seeded brush and print recipes. No downloaded plates."""
    tasks=[
        ("orbit","atlantic",("atlantic","fronts","atlantic-far","fronts-far")),
        ("orbit","sky",("river",)),("orbit","paper",("stock",)),
        ("orbit","fire",("fire","fire-far")),("orbit","aureole",("aureole","aureole-far")),
        ("horizon","arch-stone",("arch-pigment","arch-shale")),
        ("horizon","afterglow",("art/evening-fold","art/mountain-pass","art/lake-shore","art/cutout","art/still-water")),
        ("horizon","grain",("art/wind-grain","art/midnight-grain")),
        ("horizon","light",("art/wind","art/midnight","art/brass")),
        ("horizon","skybank",("art/crossing",)),
        ("horizon","rail-folds",("art/rail-blue","art/rail-lilac","art/rail-indigo","art/rail-copse"))
    ]
    def paint(job):
        folder,recipe,files=job
        dst=ORBIT if folder=="orbit" else FILM
        src=SCRIPTS/folder
        outputs=[dst/(k+".png") for k in files]
        age=max(p.stat().st_mtime for p in src.iterdir() if p.suffix in (".mjs",".json"))
        if force or any(not p.exists() or p.stat().st_mtime<age for p in outputs):
            print('Painting',recipe,flush=True)
            run(["node",src/(recipe+".mjs"),"art"],cwd=dst,check=True)
            for p in outputs:
                if not p.is_file():raise FileNotFoundError(p)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(paint,tasks))
    pigment.make(force)


def orbit():
    for py in ("take","ink"):
        run([sys.executable,"-B",SCRIPTS/"orbit"/(py+".py")],cwd=ORBIT,check=True)
    # Parent and nest use the same brush prints and sun.
    for f in ("flight.nothing","ink.nothing"):
        p=ORBIT/f
        p.write_text(p.read_text().replace('href="art/','href="../art/'))
    run([sys.executable,"-B",SCRIPTS/"bridge.py"],cwd=FILM,check=True)


def carriage():
    lake.make()
    acting.portrait()
    acting.reflection()
    gesture.cloth()
    traveller.make()
    gesture.play("last-time",lake.LAST,lake.END-lake.LAST)
    interior.make()
    cup.make()
    measure.make()


def timeline():
    text=(ROOT/"cut.timeline").read_text()
    copyfile(ROOT/"English.srt",FILM/"English.srt")
    (FILM/"composition.timeline").write_text(text)
    alternate_endings(text)


def alternate_endings(text):
    """Keep the window-seat return and the earlier insert available for comparison."""
    cup_shot="[3760,3832) V1 the-cup.nothing"
    window_shot="[3352,3592) V1 this-window.nothing"
    if text.count(cup_shot)!=1 or text.count(window_shot)!=1:
        raise ValueError("Check the passenger and cup placements in cut.timeline")
    # Both alternates return to the wide shot after the hand comes down.
    wide=text.replace(cup_shot,"[3760,3832) V1 this-window.nothing in 408")
    early=wide.replace(window_shot,
        "[3352,3544) V1 this-window.nothing\n[3544,3592) V1 the-cup.nothing")
    for name,edit in (("window-seat",wide),("coffee-before",early)):
        alt=[]
        shots=[]
        # Each native timeline looks up into the main project, so the cup,
        # original shots and sound tracks all have a single editable source.
        for line in edit.splitlines():
            if line.startswith("marker cup "):
                continue
            if name=="coffee-before" and line.startswith("marker arrival "):
                alt.append('marker cup range [3544f,3592f) "A reflection on the sill"')
            if line.startswith('['):
                span,track,source=line.split(' ',2)
                shots.append((int(span[1:].split(',')[0]),f"{span} {track} ../{source}"))
            else:
                alt.append(line)
        # The first insert starts after the light-years overlay on V3.
        alt.extend(row for _,row in sorted(shots,key=lambda shot:shot[0]))
        folder=FILM/name
        folder.mkdir(exist_ok=True)
        (folder/"composition.timeline").write_text("\n".join(alt)+"\n")


def main(force=False):
    stage()
    textures(force)
    orbit()
    carriage()
    finish.make()
    timeline()


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repaint",action="store_true",help="remake even cached pigment prints")
    main(ap.parse_args().repaint)
