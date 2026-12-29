import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { parse } from "yaml";
import type { FilmArtwork } from "../../../registry/artwork";
import artwork from "../../public/artwork.json";
import { films as sources, type Slug } from "../../../registry/film/config";
import catalog from "../../public/registry/v1/index.json";

// The site builds in www/. Bun can also run all tests from the repository root.
export const repositoryRoot = existsSync(resolve(process.cwd(), "registry/film/releases.json"))
  ? process.cwd() : resolve(process.cwd(), "..");

// Editorial selection for the website. Adding a work-in-progress folder never lists it.
interface Selection {
  slug: Slug;
  title?: string;
  category: string;
  guide: string;
  technique: string;
  experiment: string;
}

function selectFilm(selection: Selection) {
  const { slug, guide } = selection;
  const { shots, fps, frames, silent, cover } = sources[slug];
  const release = catalog.examples.find(entry => entry.id === slug);
  if (!release?.preview) throw new Error(`Registry entry or preview missing for ${slug}`);
  const pins: FilmArtwork = artwork.films[slug];
  if (pins.videoSha256 !== release.film.video.sha256) throw new Error(`Artwork mismatch for ${slug}`);
  const { repository, revision, path } = release.source;
  const readme = readFileSync(resolve(repositoryRoot, slug, "README.md"), "utf8");
  const frontMatter = /^---\r?\n([\s\S]+?)\r?\n---\r?\n/.exec(readme);
  if (!frontMatter) throw new Error(`Missing front matter in ${slug}/README.md`);
  const data = parse(frontMatter[1]);
  if (data?.slug !== slug || typeof data.name !== "string" || !data.name.trim() ||
      typeof data.description !== "string" || !data.description.trim()) {
    throw new Error(`Check slug, name and description in ${slug}/README.md`);
  }

  const source = `${repository}/tree/${revision}/${path}`;
  const images = shots.map(([frame, alt]) => ({
    frame, alt,
    src: frame === cover
      ? new URL(release.thumbnail.url, catalog.assetBase).href
      : new URL(pins.stills[frame].url, artwork.assetBase).href,
  }));
  const poster = images.find((shot) => shot.frame === cover);
  if (!poster) throw new Error(`Missing cover frame for ${slug}`);
  // Match the elapsed-time display in native video controls.
  const seconds = Math.floor(frames / fps);
  return {
    slug, source, poster, images, fps,
    silent,
    video: new URL(release.film.video.url, catalog.assetBase).href,
    download: new URL(release.project.url, catalog.assetBase).href,
    size: release.project.bytes >= 1_000_000
      ? (release.project.bytes / 1_000_000).toFixed(1) + " MB"
      : Math.ceil(release.project.bytes / 1000) + " KB",
    entrypoint: release.entrypoint,
    captions: pins.captions ? new URL(pins.captions.url, artwork.assetBase).href : undefined,
    preview: new URL(release.preview.url, catalog.assetBase).href,
    title: selection.title ?? (data.name as string),
    name: data.name as string,
    tags: data.tags as string[],
    description: data.description as string,
    category: selection.category,
    technique: selection.technique,
    experiment: selection.experiment,
    frames,
    duration: `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`,
    instructions: `${source}#${guide}`,
  };
}

export const films = [
  selectFilm({
    slug: "film-tom-tom",
    category: "Title sequence",
    guide: "how-to-open-or-run",
    technique: "At the cut from the taxi to the band, the headlamp becomes a drum. Compare frames 411 and 412. Two cameras line up the circles at exactly the same size.",
    experiment: "Change the camera elevation in tools/avenue.py and rebuild the street shot. Watch how the taxi roof widens as the windows get shorter.",
  }),
  selectFilm({
    slug: "film-stellar-parallax",
    title: "Stellar Parallax",
    category: "Animated short",
    guide: "from-source",
    technique: "In the Passenger 04C cut, a wink turns the distance between two eyes into a ruler. The glint in the open eye peaks at frame 345, the same instant as frame 39 in the standalone wink.",
    experiment: "Open the two alternate endings in film/coffee-before and film/window-seat. Compare how long you can follow Vega when the edit moves the coffee close-up or leaves it out.",
  }),
  selectFilm({
    slug: "film-grida-logo-motion",
    category: "Motion graphics",
    guide: "how-to-open-or-run",
    technique: "Three drawing tools trace the Grida symbol. At frame 48 the symbol starts sliding left, and a moving mask reveals the wordmark on the second video track.",
    experiment: "Add “track V2 off” after the composition line in composition.timeline. Scrub frames 48 to 64 to see the slide on its own, then remove the line to restore the lettering.",
  }),
];

export type Film = (typeof films)[number];
export const cards = films.map(({ slug, title, category, duration, poster, preview }) =>
  ({ slug, title, category, duration, poster, preview }));
