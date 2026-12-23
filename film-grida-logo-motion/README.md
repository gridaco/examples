---
name: Grida Logo Motion
slug: film-grida-logo-motion
description: Three drafting compasses draw the Grida symbol in white ink before the name slides into place.
tags: [branding, typography, motion]
framework: Nothing
homepage: null
---

# Grida Logo Motion

Three drafting compasses trace the curves of the Grida symbol. The tools clear the frame, the symbol slides left, and a moving mask reveals the name beside it.

The [film](composition.timeline) is silent and runs for 95 frames at 24 fps on a 1920 × 1080 canvas.

## How to open or run

Open this folder in Grida Film. The lettering uses Helvetica Neue Bold. Keep Helvetica Neue installed for the authored appearance. The symbol and drawing tools are paths. Tested with [Nothing 0.9.10](https://github.com/gridaco/nothing/releases/tag/v0.9.10) on Apple silicon with Metal. All 95 frames and the cover match 0.9.8 pixel for pixel.

From the project folder on an Apple silicon Mac, install the released runtime with npm and run these commands. Nothing renders the timeline over black. The standalone cover retains transparency, so view it against a dark background. Choose a fresh output directory on another run.

```sh
npm install --prefix .local/nothing libnothing@0.9.10
export NOTHING_BIN="$PWD/.local/nothing/node_modules/@nothing-sdk/runtime-darwin-arm64/native/nothing"
"$NOTHING_BIN" check .
"$NOTHING_BIN" inspect .
"$NOTHING_BIN" check thumbnail.nothing
mkdir -p renders
"$NOTHING_BIN" render . --strict --frames 0,12,24,36,48,55,64,94 --out renders/film
"$NOTHING_BIN" render thumbnail.nothing --strict --frames 0 --out renders/cover
```

## How it works

- [Drawing the symbol](scenes/grida-instrument-contact-trigger.nothing). Each compass turns around a fitted center. Stroke trim follows the moving nib, and the temporary guides fade behind it.
- [Moving the symbol](scenes/grida-symbol-contact-trigger.nothing). On V1 the finished symbol begins a 286-pixel slide to the left at frame 48. The [lettering](scenes/grida-wordmark-helvetica-clipped.nothing) starts on V2 at the same frame. Its clipping edge follows the symbol.
- [Project cover](thumbnail.nothing). The cover samples frame 73 of the [symbol-only drawing](scenes/grida-instrument-drawing.nothing).

Try adding `track V2 off` immediately after the composition line. Scrub frames 48 to 64 to see the symbol’s motion on its own, then remove the line to bring back the lettering.

## Artwork and measurements

The animation studies Grida’s published symbol. The included [symbol SVG](assets/grida/grida-symbol-240-dark.svg) is an unmodified copy from the Grida repository and carries the [upstream Apache 2.0 license](assets/grida/LICENSE). See Grida’s brand page for the official assets and logo usage. [Source SVG](https://github.com/gridaco/grida/blob/42f50f6eeab49b783fdd122a0f6ff0eaef59a90a/editor/public/brand/grida-symbol-240-dark.svg) · [Grida brand](https://grida.co/brand)

Run `python3 tools/measure_symbol.py` to reproduce the circle fits. The Python script samples each SVG cubic at 1,001 points. The fits are a reconstruction from the published geometry.

| Curve | Center in SVG units | Radius | Largest sampled radial error |
| --- | --- | ---: | ---: |
| Crown | 84.458, 82.416 | 71.414 | 0.042 |
| Inside return | 155.274, 119.217 | 71.618 | 0.022 |
| Right shoulder | 155.424, 154.197 | 71.568 | 0.026 |
