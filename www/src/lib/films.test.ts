import { test, expect } from "bun:test";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { cards, films } from "./films";
import { site } from "../../site.config";
import releases from "../../../registry/film/releases.json";

const www = resolve(import.meta.dir, "../..");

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

test("Stellar Parallax serves its English cues from the website", () => {
  const film = films.find(({ slug }) => slug === "film-stellar-parallax")!;
  expect(film.captions).toBe(site.basePath + "/captions/passenger-04c.en.vtt");
  const text = readFileSync(resolve(www, "public" + film.captions!.slice(site.basePath.length)), "utf8");
  expect(text.startsWith("WEBVTT")).toBe(true);
  expect(text.match(/ --> /g)).toHaveLength(50);
});

for (const film of films) {
  test(`${film.title} has complete stills in frame order`, () => {
    expect(film.images).toContain(film.poster);
    expect(film.preview.startsWith(site.basePath + "/previews/")).toBe(true);
    expect(existsSync(resolve(www, "public" + film.preview.slice(site.basePath.length)))).toBe(true);
    let last = -1;
    for (const { src, frame, alt } of film.images) {
      expect(frame).toBeGreaterThan(last);
      expect(frame).toBeLessThan(film.frames);
      expect(alt.trim()).not.toBe("");
      expect(src.startsWith(site.basePath + "/stills/")).toBe(true);
      expect(existsSync(resolve(www, "public" + src.slice(site.basePath.length)))).toBe(true);
      last = frame;
    }
  });
}
