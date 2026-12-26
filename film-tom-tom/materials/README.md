# Gouache sheets

These two source paintings were generated with the built-in ImageGen tool. They are raw paint for the masks and meshes in the title sequence. All figures, vehicles, lettering and timing live in the drawing scripts. The full prompts are in [the generation notes](prompts.txt).

| Source sheet | Top left | Top right | Bottom left | Bottom right |
| --- | --- | --- | --- | --- |
| [gouache.png](gouache.png) | Ochre | Indigo | Cream | Vermilion |
| [night.png](night.png) | Jade | Carbon | Blue | Wine |

Both sheets are 1,254 × 1,254 pixels. [pigment.py](../tools/pigment.py) gives each colour 12 pixels of margin inside its quarter. The source points on the paint never move. The destination points travel with the drawing. A closed path trims a patch, for example at the fender or edge of an ivory key.

To change one material, replace its quadrant with your own painting at the same size. The project generator copies each sheet once to the folder containing the cels. You can also replace the copy in a generated project to revisit the colour without rebuilding the animation.

## Headlamp flare

[flare.png](flare.png) is one 1536 × 768 diffraction image on black. [flare_plate.py](../tools/flare_plate.py) shapes a six-bladed aperture and samples the diffraction pattern at different wavelengths. Thin vertical filaments produce the horizontal streak. Run `"$PYTHON" -B tools/flare_plate.py` from the film folder to regenerate the image after changing the filter. Nothing positions and screen-blends it on the cab and drum shots. No frame-by-frame processing is needed outside the renderer.
