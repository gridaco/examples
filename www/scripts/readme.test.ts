import { expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { canonical } from "../site.config";
import catalog from "../public/registry/v1/index.json";
import { films, repositoryRoot } from "../src/lib/films";
import { updateReadme } from "./readme";

const start = "<!-- BEGIN film gallery -->";
const end = "<!-- END film gallery -->";

test("the checked-in gallery is current (run bun run readme to refresh)", () => {
  const readme = readFileSync(resolve(repositoryRoot, "README.md"), "utf8");
  expect(updateReadme(readme)).toBe(readme);
});

test("each poster opens its film in gallery order, with a separate pinned source", () => {
  const gallery = updateReadme(start + end);
  const links = [...gallery.matchAll(/<a href="([^"]+)"><img src="([^"]+)"/g)];
  expect(links.map(match => match.slice(1))).toEqual(catalog.examples.map(entry => [
    canonical("/" + entry.id), new URL(entry.thumbnail.url, catalog.assetBase).href,
  ]));
  for (const film of films) expect(gallery).toContain(`href="${film.source}">Source</a>`);
  expect(gallery).not.toMatch(/\.(mp4|zip|vtt)/);
});

test("regeneration preserves prose, escapes metadata and wraps after three films", () => {
  const film = { ...films[0], title: 'A & B <test>', poster: { ...films[0].poster, alt: '"Jazz" & blues' } };
  const selection = [film, film, film, film];
  const result = updateReadme(`Intro\r\n${start}\r\nold\r\n${end}\r\nNotes`, selection);
  expect(result.startsWith(`Intro\r\n${start}\r\n`)).toBe(true);
  expect(result.endsWith(`${end}\r\nNotes`)).toBe(true);
  expect(result).not.toContain("old");
  expect(result).toContain("A &amp; B &lt;test&gt;");
  expect(result).toContain('alt="&quot;Jazz&quot; &amp; blues"');
  expect(result.match(/<tr>/g)).toHaveLength(2);
  expect(result.match(/<img /g)).toHaveLength(4);
  expect(updateReadme(result, selection)).toBe(result);
});

test("missing, reversed or duplicate markers cannot overwrite the README", () => {
  for (const text of ["", start, end, end + start, start + start + end, start + end + end]) {
    expect(() => updateReadme(text)).toThrow("gallery markers");
  }
});
