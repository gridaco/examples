# Drawing the mouse

[The angle study](tools/mouse_turn.py) and the film share one [mouse drawing](tools/mouse_angles.py). Start with `low.nothing` and `standing.nothing`. Each sheet shows eight bearings. The two in-between sheets offset the view by 22.5 degrees. The camera angles on `elevated.nothing` come from the taxi and piano shots. The film draws each exposure at the camera’s actual angle.

The [opening](tools/listening.py) uses the same eyes in shadow and in light. Read the glance first, then the nose and finally the ears. The head turns before the body. The wrists gather near the chest while the heels stay apart. `take` opens the lids, `fold` lays back the ears and `sweep` moves the tip of the resting tail. The coat and belly use painted patches clipped to the contours. The paper fibres come from `stock.png`.

[The contact chart](tools/rat_motion.py) records both sets of wrists and heels. [The shot code](tools/mouse_cast.py) places the hip 61 units behind the registration point. Each unit on the chart equals four drawing units. On the wire the two lanes of paws narrow to fit the cable. The far limbs pass behind the body as the camera turns. At the piano and the typewriter the footfalls follow the keys while the tail follows the uninterrupted playback clock.

The frames below are those of the finished film.

| Frames | What to check |
| --- | --- |
| 14–67 | The pupils pick a direction in the dark. The same eyes emerge as the camera clears the tank. Watch the transition from standing to the first bound. |
| 229–358 | The wrists grip the taxi sign. The hips swing wide and the feet scramble for purchase. |
| 678–705, 813–847 | The foreground shoe hides the runner. At the piano the near paw follows the falling key. |
| 1025–1026, 1180–1184 | The stride continues onto the page. The discarded paper flattens an ear before the mouse springs back up. |
| 1204–1351 | The camera circles the wire. Check the push at 1271, the moon at 1279 and the landing at 1287. |
| 1403–1438 | The forepaws brake. The mouse rises and turns to read the marquee before taking off again. |
| 1466–1474, 1491–1545 | Follow the tail through the reversal at the dog, then its curl and release on the clock. |
| 1575–1614 | [The hanging pose](tools/last_grip.py) pins the forepaws to the E in UNIVERSE. The feet search for purchase and the head turns before the fall. |

The [character drawings and stills from Ratatouille](https://www.pixar.com/ratatouille), [Brad Bird’s interview](https://www.awn.com/animationworld/ratatouille-pixar-style-bon-app-tit) and [Michael Venturini’s account of animation tests](https://www.dvdtalk.com/features/ratatouille_a_d.html) informed the character’s weight shifts and independent head turns.

To check the drawing before building a shot, install the tools as in the [README](README.md#how-to-open-or-run) and run these commands from the film folder. Give each study a new folder.

```sh
"$PYTHON" -B tools/mouse_turn.py renders/mouse-views listen turn taxi piano wire
"$NOTHING_BIN" export --strict renders/mouse-views --out renders/mouse-views.mp4
"$PYTHON" -B tools/rat_study.py renders/studies
"$NOTHING_BIN" render --strict renders/studies/rooftop.nothing --frames 0 --out renders/rooftop
"$NOTHING_BIN" export --strict renders/studies --out renders/standing-turn.mp4
"$PYTHON" -B tools/mouse_master.py renders/mouse-profile
"$NOTHING_BIN" export --strict renders/mouse-profile --out renders/the-gap.mp4
```

| Study | What it shows |
| --- | --- |
| [mouse_turn.py](tools/mouse_turn.py) | Eight main views and eight in-betweens for the low and standing poses, eight elevated views, and the mouse on paper, on the taxi, at the piano and on the wire. Pass just the shot names you need. |
| [rat_study.py](tools/rat_study.py) | Contact sheets for the rooftop, the turn, the vault and the listening pose, and a five-second standing turn. |
| [mouse_master.py](tools/mouse_master.py) | The original profile test, a seven-second jump with 17 controls. The [acting guide](tools/mouse_profile.md) explains how to direct them. |

The study folders pass `nothing check` with Nothing 0.9.10 and `libnothing` 0.9.10. The labels on the drawings belong to the studies only.

The key, breakdown and overlap passes draw on [Manamations’ hopping mouse study](https://manamations.com/design-animation-tests/). The spine and contact pass follows [Daniel Fotheringham’s quadruped workflow](https://danielfotheringham.com/quad-blog-beta/method/five-step-quadruped-method/). The offset between landing and compression follows [Jason Martinsen’s jump lesson](https://www.animationmentor.com/blog/tutorial-animate-a-jump-and-land/). For the transition from tucked to extended hind legs, see the [gap-crossing rodent study, figure 5](https://www.nature.com/articles/s41592-022-01634-9).
