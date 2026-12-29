import { test, expect } from "bun:test";
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import { cards, films } from "./films";
import { site } from "../../site.config";
import catalog from "../../public/registry/v1/index.json";
import artwork from "../../public/artwork.json";
import type { FilmArtwork } from "../../../registry/artwork";
import releases from "../../../registry/film/releases.json";

const www = resolve(import.meta.dir, "../..");

test("gallery cards and detail navigation follow the published catalog order", () => {
  const ids = catalog.examples.map(entry => entry.id);
  expect(films.map<string>(film => film.slug)).toEqual(ids);
  expect(cards.map<string>(card => card.slug)).toEqual(ids);
});

test("each listed project has one route and revision-pinned source", () => {
  expect(new Set(films.map((film) => film.slug)).size).toBe(films.length);
  for (const film of films) {
    expect(film.slug).toMatch(/^film-[a-z0-9]+(-[a-z0-9]+)*$/);
    expect(film.source).toMatch(/\/tree\/[a-f0-9]{40}\//);
    const folder = film.source.split("/").slice(7).join("/");
    expect(folder.split("/")[0]).toBe(film.slug);
    expect(existsSync(resolve(www, "..", folder, "README.md"))).toBe(true);
  }
});

test("full films have immutable URLs and stay off the gallery", () => {
  for (const film of films) {
    expect(Object.keys(releases[film.slug]).sort()).toEqual(["bytes", "videoSha256"]);
    expect(releases[film.slug].bytes).toBeGreaterThan(0);
    const url = new URL(film.video);
    expect(url.origin).toBe(site.media);
    expect(url.pathname).toMatch(/^\/assets\/[a-f0-9]{64}\/film\.mp4$/);
  }
  for (const card of cards) {
    expect(card).not.toHaveProperty("video");
    expect(card).not.toHaveProperty("captions");
  }
});

test("Stellar Parallax uses the pinned English track outside the install catalog", () => {
  const film = films.find(({ slug }) => slug === "film-stellar-parallax")!;
  expect(film.captions).toBe(new URL(artwork.films["film-stellar-parallax"].captions.url, site.media).href);
  expect(film.captions).toMatch(/\/assets\/[a-f0-9]{64}\/captions\.en\.vtt$/);
  expect(films.filter(film => film.captions)).toHaveLength(1);
});

for (const film of films) {
  test(`${film.title} has complete stills in frame order`, () => {
    expect(film.images).toContain(film.poster);
    const entry = catalog.examples.find(item => item.id === film.slug)!;
    const pins: FilmArtwork = artwork.films[film.slug];
    expect(film.preview).toBe(new URL(entry.preview.url, site.media).href);
    expect(film.poster.src).toBe(new URL(entry.thumbnail.url, site.media).href);
    let last = -1;
    for (const { src, frame, alt } of film.images) {
      expect(frame).toBeGreaterThan(last);
      expect(frame).toBeLessThan(film.frames);
      expect(alt.trim()).not.toBe("");
      const pin = frame === film.poster.frame ? entry.thumbnail : pins.stills[frame];
      expect(src).toBe(new URL(pin.url, site.media).href);
      last = frame;
    }
  });
}
