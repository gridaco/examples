// Frame numbers are zero-based. The end of a preview is exclusive.
export interface FilmConfig {
  name: string;
  cover: number;
  entrypoint: string;
  subfolder?: string;
  frames: number;
  fps: number;
  silent: boolean;
  subtitleSource?: string; // Project-relative SRT to embed during encoding.
  preview: [number, number];
  shots: [frame: number, alt: string][];
}

export const films = {
  "film-tom-tom": {
    name: "tom-tom",
    cover: 57,
    entrypoint: "composition.timeline",
    frames: 1647,
    fps: 24,
    silent: false,
    preview: [57, 154],
    shots: [
      [57, "A mouse listens on a rooftop against the orange Manhattan skyline."],
      [229, "The mouse clings to the roof light of a yellow taxi."],
      [411, "The taxi headlamp fills the frame with a horizontal flare."],
      [412, "The drum takes the place of the headlamp as the beater rises into view."],
      [501, "A jazz trio plays in three overlapping spotlights."],
      [1279, "The mouse leaps across a full moon."],
      [1425, "The Tom Tom marquee lights up above the rooftops."],
    ],
  },
  "film-stellar-parallax": {
    name: "passenger-04c",
    cover: 345,
    entrypoint: "film/composition.timeline",
    subfolder: "passenger-04",
    frames: 4111,
    fps: 24,
    silent: false,
    subtitleSource: "passenger-04/English.srt",
    preview: [306, 392],
    shots: [
      [32, "A passenger holds her thumb up to a star through a train window."],
      [249, "Vega shines next to the passenger’s reflection in the glass."],
      [345, "A star glints in the passenger’s open eye as she winks."],
      [382, "The passenger looks up at the night sky with both eyes open."],
    ],
  },
  "film-grida-logo-motion": {
    name: "logo",
    cover: 81,
    entrypoint: "composition.timeline",
    frames: 95,
    fps: 24,
    silent: true,
    preview: [0, 95],
    shots: [
      [30, "Fine white compass lines start tracing arcs on black."],
      [45, "White strokes begin to fill the Grida symbol."],
      [62, "The lettering emerges from behind the moving symbol."],
      [81, "The finished white Grida wordmark on black."],
    ],
  },
} satisfies Record<string, FilmConfig>;

export type Slug = keyof typeof films;
