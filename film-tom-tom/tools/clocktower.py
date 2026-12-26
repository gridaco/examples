"""A minute hand, an elevated clock and the drop to West 42nd Street."""

import math
import pigment as ink
from typesetting import set_line
from common import FPS
from cutouts import edge, place
from drawing import paint
from manhattan import CREAM as IVORY
from transitions import ease

INK = "#160F24FF"


def dial(g, f):
    """The clock that opens the split screen carries the editor's credit."""
    bracket(g, f)
    bezel(g)
    figures(g)
    # The editor takes the clockmaker's place. The inscription shares the
    # dial's centre and passes behind the hands when they turn.
    for word, y, size, tracking, weight in (
        ("EDITED BY", 68, 21, 5, 400),
        ("MARGUERITE", 115, 36, 2.1, 700),
        ("OKAFOR", 159, 39, 4, 700),
    ):
        set_line(g, word, (0, y), font="Futura", size=size, tracking=tracking, weight=weight, fill=INK)
    # The long hands settle into 2:17. The escapement and its shadow
    # advance together on the first downbeat and hold for a full second.
    seconds_angle = 6 * ((f - FPS) // FPS)
    tick = (
        ease((f - 22) / 5) + 0.2 * math.sin((f - 27) * 0.96) * math.exp(-max(0, f - 27) / 4)
        if f > 27
        else ease((f - 22) / 5)
    )
    # The hands throw their shadows in the same direction through the tick.
    shadow = g.group(at=(5, 8), opacity=0.34)
    for layer, color in ((shadow, "#902923FF"), (g, INK)):
        hour = place(layer, (0, 0), 68 + 0.5 * tick)
        hour.path("M-9 36 L-7 -49 L-18 -101 L0 -152 L17 -101 L7 -49 L10 36 L0 45 Z", fill=color)
        minute = place(layer, (0, 0), 96 + 6 * tick, 1, .82)
        minute.path("M-7 32 L-4 -97 L-11 -175 L0 -226 L11 -174 L5 -97 L8 33 L0 41 Z", fill=color)
        if layer is g:
            hour.path("M-6 -100 L0 -130 L5 -100 L0 -77 Z", fill="#FFB748FF")
            minute.path("M-3 -174 L0 -199 L3 -174 L0 -144 Z", fill=IVORY)
        second = place(layer, (0, 0), seconds_angle)
        red = "#C92518FF" if layer is g else color
        second.path("M-2 33 L-1 -228 L3 -238 L3 33 Z", fill=red)
        second.circle(at=(0, 33), r=7, fill=red)
        layer.circle(at=(0, 0), r=20, fill=color)
    g.circle(at=(0, 0), r=11, fill="#F27E35FF")


# Each arc uses a different tracing so the brass doesn't look machined.
GLASS = ("M-2 -269 C158 -277 277 -140 271 0 C265 153 147 273 -18 267 "
         "C-169 261 -286 151 -278 -13 C-268 -171 -165 -261 -2 -269 Z")


def bracket(g, f):
    # Cast-iron quarter circle set into the station canopy.
    g.path("M-538 -305 Q-351 -284 -267 -120 L-282 -94 Q-372 -243 -546 -254 Z "
           "M-509 -259 L-704 -1 L-711 52 L-487 -252 Z", fill=INK)
    g.path("M-706 -1 L-511 -250 L-530 -217 Z M-437 -283 Q-357 -246 -314 -183 Q-377 -247 -437 -283 Z", fill="#A75D46FF")
    g.path("M-222 -312 L-217 -192 L-192 -195 L-199 -314 Z "
           "M182 -308 L189 -181 L213 -188 L206 -309 Z", fill=INK)
    rail = edge([(-704, -324), (258, -316), (270, -297), (-709, -269)], 27, f, 0.69)
    g.path(rail, fill=INK)
    ink.lay(g, ink.INDIGO, (-720, -339, 288, -253), opacity=.48, mask=rail)
    g.path("M-705 -321 Q-288 -325 258 -316 L259 -311 L-701 -313 Z", fill="#B96844FF")


def bezel(g):
    rim = ("M-11 -303 C156 -314 310 -181 309 -2 C306 172 157 302 -14 301 "
           "C-186 300 -317 166 -311 -13 C-303 -182 -194 -293 -11 -303 Z")
    g.path(rim, fill=INK)
    ink.lay(g, ink.INDIGO, (-326, -318, 325, 318), opacity=.56, mask=rim, turn=1)
    # A short scuffed patch of ochre where the rim catches the sky.
    g.path("M-271 -68 Q-256 -142 -193 -203 L-209 -182 L-185 -205 "
           "Q-250 -140 -271 -68 Z M-185 -212 Q-141 -254 -77 -268 Q-134 -249 -185 -212 Z",
           fill="#BC6D42FF")
    g.path(GLASS, fill=paint.linear((-188, -231), (73, 196), [
        (0, "#D09862FF"), (0.34, "#FFDC99FF"), (1, "#FFE6ADFF")]))
    # The same bristle marks return under the editor's credit on television.
    ink.lay(g, ink.CREAM, (-292, -288, 286, 281), opacity=.51, mask=GLASS)
    g.path("M-278 -13 C-268 -171 -165 -261 -2 -269 C158 -277 277 -140 271 0 "
           "C241 -131 137 -253 -2 -245 C-141 -238 -286 -108 -252 105 "
           "Q-281 53 -278 -13 Z", fill="#8E36264C")


def figures(g):
    # Four tall hand-lettered figures, with one stroke for each other hour.
    for i in range(12):
        if i % 3:
            mark = place(g, (0, 0), i * 30)
            mark.path("M-5 -221 L6 -222 L4 -197 L-3 -196 Z", fill=INK)
    g.path("M-33 -216 L-19 -229 L-15 -229 L-15 -185 L-8 -183 L-30 -183 L-24 -186 "
           "L-24 -219 Z M-4 -216 C-5 -235 27 -234 25 -215 Q24 -208 15 -202 "
           "L1 -191 L19 -191 L26 -198 L23 -183 L-6 -183 L-6 -187 "
           "Q17 -207 15 -221 C13 -232 -2 -226 2 -220 Q11 -215 3 -212 Q-3 -210 -4 -216 Z", fill=INK)
    g.path("M190 -17 Q198 -28 214 -24 C230 -20 222 -4 211 -3 C234 -1 229 26 206 25 "
           "C188 24 188 11 196 11 Q201 11 201 18 Q208 28 215 16 Q220 0 200 -1 "
           "L200 -4 C220 -7 214 -31 196 -17 L192 -12 Z", fill=INK)
    for offset, turn in (((0, 0), 0), ((-207, 206), 180)):
        p = place(g, offset, turn)
        p.path("M14 181 C-4 190 -7 203 -7 213 C-7 232 9 230 8 213 "
               "C7 201 -1 199 -9 210 L-8 205 C7 190 24 207 16 222 "
               "C8 237 -18 233 -17 212 Q-16 184 14 181 Z", fill=INK)
