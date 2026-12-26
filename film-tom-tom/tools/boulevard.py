"""Shop windows and neon washed across the far side of the avenue."""

from cutouts import place
from drawing import paint


def boulevard(g, f, pan, width=1920):
    """The curved transom frames the street sign. A record anticipates the drum."""
    p = place(g, (-pan, 0))
    p.path(f"M-500 -1350 H{pan+width+900} V687 H-500 Z",
           fill=paint.linear((0, -150), (0, 690), [(0, "#221F46FF"), (1, "#114757FF")]))
    glass = paint.radial((1311, 499), 368, [
        (0, "#4AEDADFF"), (0.56, "#00AD8DFF"), (1, "#184461FF")
    ])
    p.path("M943 688 L951 440 C957 83 1633 96 1648 401 L1656 687 Z", fill=glass)
    p.path("M1044 397 C1112 169 1522 173 1588 381 "
           "C1508 199 1124 203 1044 397 Z M1081 423 Q1258 180 1538 329 "
           "Q1317 226 1081 423 Z", fill="#A4FCD548")
    p.path("M1021 457 Q1041 299 1199 259 Q1029 275 1006 453 L999 684 "
           "L1010 684 Z M1423 256 Q1590 296 1593 456 L1600 678 L1587 679 "
           "Q1611 368 1423 256 Z", fill="#103351FF")
    p.path("M1357 686 L1538 364 L1570 435 L1431 678 Z "
           "M1334 680 L1521 341 L1526 352 L1356 658 Z", fill="#EDFFC940")
    p.path("M1018 599 Q1312 608 1596 601 L1598 684 L1012 685 Z", fill="#153049FF")
    # Several runs of scalloped canvas, with glowing light under the valance.
    for i, (x, w, h) in enumerate(((1691, 771, 366), (2521, 584, 333), (3210, 1030, 379),
                                    (4294, 751, 310), (5130, 991, 326))):
        if x > pan + width + 500 or x < pan - 1300:
            continue
        shop = place(p, (x, 0), sx=w / 820)
        shop.path("M-16 688 L-9 112 Q242 74 842 119 L830 689 Z",
                  fill="#182040FF" if i % 2 == 0 else "#282449FF")
        tint = "#FF994BFF" if i % 2 == 0 else "#04B09EFF"
        for j in range(4):
            pane = place(shop, (j * 194 + 31, h))
            pane.path("M1 0 L181 3 L178 294 L4 302 Z",
                      fill=paint.linear((32, -14), (85, 277), [(0, "#552945FF"), (1, tint)]))
            if j != 1:
                pane.path("M8 218 L168 54 L168 103 L38 230 Z", fill="#FFE49228")
        shop.path(f"M-11 {h+1} L44 {h-125} Q331 {h-112} 793 {h-121} L834 {h+23} Z",
                  fill="#04757BFF")
        for j in range(10):
            stripe = place(shop, (82 * j, h))
            stripe.path(f"M0 3 L{47 - j * 8} -115 L{118 - j * 8} -117 L83 2 "
                        "Q80 54 41 48 Q1 51 0 3 Z", fill="#159892FF" if j % 2 else "#173858FF")
            stripe.path("M4 13 Q41 80 82 11 Q56 89 4 13 Z", fill="#80FCD585")
        if i == 0:
            record = place(shop, (406, 205), -11)
            record.circle(at=(0, 0), r=164, fill="#D15844FF")
            record.circle(at=(0, 0), r=156, fill="#160F2CFF")
            record.path("M-128 -71 Q-112 -109 -50 -135 L-16 -61 L-49 -34 Z "
                        "M116 81 Q94 115 56 129 L21 59 L49 28 Z", fill="#4C456AFF")
            record.circle(at=(0, 0), r=43, fill="#FF5935FF")
            record.circle(at=(0, 0), r=9, fill="#FFD87AFF")
    p.path("M-190 648 Q2651 659 6887 646 L6995 689 L-187 692 Z", fill="#211738FF")
