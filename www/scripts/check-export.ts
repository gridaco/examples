import assert from "node:assert/strict";
import { checkGalleryPins, parseArtwork } from "../../registry/artwork";
import { parseLocalCatalog, artifact } from "../../registry/catalog";
import { checkOrder } from "../../registry/order";
import { filmAsset } from "../../registry/cdn";
import releases from "../../registry/film/releases.json";
import { films as sources } from "../../registry/film/config";
import { readFileSync, readdirSync } from "node:fs";
import { canonical, site } from "../site.config";
import { films } from "../src/lib/films";

const read = (file: string) => readFileSync("out/" + file, "utf8");
const home = read("index.html");
const guide = read("llms.txt");
const index = parseLocalCatalog(JSON.parse(read("registry/v1/index.json")));
const artwork = parseArtwork(JSON.parse(read("artwork.json")));
assert.equal(read("artwork.json"), readFileSync("public/artwork.json", "utf8"));
checkGalleryPins(index, artwork);
for (const path of readdirSync("out", { recursive: true })) {
  assert(!/\.(mp4|webp|vtt|zip)$/i.test(String(path)), `Unexpected example media in static export: ${path}`);
}
checkOrder(index.examples);
const ids = index.examples.map(item => item.id);
assert.deepEqual(films.map(film => film.slug), ids, "Website order differs from the registry");
const cards = [...home.matchAll(/<a\b[^>]*\bhref="([^"]+)"/g)]
  .map(match => match[1]).filter(url => url.startsWith(site.basePath + "/film-"));
assert.deepEqual(cards, ids.map(id => site.basePath + "/" + id), "Exported gallery order differs from the registry");
const registryFiles = ["registry/v1/index.json", "registry/v1/schema.json"];
for (const path of registryFiles) {
  assert.equal(read(path), readFileSync("public/" + path, "utf8"));
}
const urls = [...read("sitemap.xml").matchAll(/<loc>([^<]+)<\/loc>/g)].map((match) => match[1]);
const expected = [canonical(), ...films.map(({ slug }) => canonical("/" + slug))];
assert.deepEqual(urls.sort(), expected.sort(), "Unexpected sitemap entries");

assert.doesNotMatch(guide, /grida-examples\.vercel\.app/i, "Deployment hostname in llms.txt");
assert(guide.includes(`](${site.cliInstall})`), "Missing CLI installation guide in llms.txt");
for (const url of [...expected, canonical("/llms.txt"), ...registryFiles.map(path => canonical("/" + path))]) {
  assert(guide.includes(`](${url})`), `Missing canonical link to ${url} in llms.txt`);
}

for (const slug of ["", ...films.map((film) => film.slug)]) {
  const html = slug ? read(slug + ".html") : home;
  const path = slug ? "/" + slug : "";
  assert(html.includes(`rel="canonical" href="${canonical(path)}"`), `Bad canonical for ${slug}`);
  assert(html.includes(`href="${site.home}" aria-label="Grida home"`), "The mark must go to Grida home");
  for (const link of [site.docs, site.downloads, site.repository, site.contact, site.privacy, site.terms]) {
    assert(html.includes(`href="${link}"`), `Missing navigation destination ${link}`);
  }
  assert(!html.includes('src="/_next/'), "Root asset path escapes /examples");
  assert(!/\/examples\/(stills|previews|captions)\//.test(html), "Unexpected local media URL");
  assert(!html.includes("/_next/image?"), "Static artwork should load directly");
}
for (const film of films) {
  const { slug, name, tags, description, poster, images, video, captions, preview, download, source, instructions } = film;
  const html = read(slug + ".html");
  const entry = index.examples.find(item => item.id === slug)!;
  assert(html.includes(`href="${download}"`), `Missing project download for ${slug}`);
  assert(html.includes(`>${entry.entrypoint}</code>`), `Missing entrypoint for ${slug}`);
  assert(html.includes(`href="${source}"`) && html.includes(`href="${instructions}"`), `Missing source links for ${slug}`);
  const command = `grida init --example ${entry.id}`;
  assert(guide.includes(`\`${command}\``), `Missing command for ${slug} in llms.txt`);
  assert(html.includes(`>${command}</code>`), `Missing visible command for ${slug}`);
  assert(html.includes('aria-label="Copy command"'), `Missing copy button for ${slug}`);
  assert(html.includes(`href="${site.cliInstall}"`), `Missing CLI installation guide for ${slug}`);
  assert.equal(entry.name, name);
  assert.deepEqual(entry.tags, tags);
  assert(html.includes(`property="og:image" content="${poster.src}"`), `Missing share image for ${slug}`);
  assert.equal(entry.description, description);
  assert.equal(entry.entrypoint, sources[slug].entrypoint);
  const folder = "subfolder" in sources[slug] ? "/" + sources[slug].subfolder : "";
  assert.equal(entry.source.path, slug + folder);
  assert.equal(entry.source.repository, site.repository);
  assert.equal(entry.film.width, 1920);
  assert.equal(entry.film.height, 1080);
  assert.equal(entry.film.fps, sources[slug].fps);
  assert.equal(entry.film.frames, sources[slug].frames);
  assert.deepEqual(entry.film.video, artifact(filmAsset(releases[slug])));
  assert(entry.preview, `Missing preview for ${slug}`);
  assert.equal(preview, new URL(entry.preview.url, index.assetBase).href);
  assert.equal(poster.src, new URL(entry.thumbnail.url, index.assetBase).href);
  assert(home.includes(preview) && home.includes(poster.src), `Gallery pins missing for ${slug}`);
  const pins = artwork.films[slug];
  for (const { frame, src } of images) {
    const pin = frame === poster.frame ? entry.thumbnail : pins.stills[frame];
    assert.equal(src, new URL(pin.url, index.assetBase).href);
    assert(html.includes(src), `Missing image for ${slug} frame ${frame}`);
  }
  const player = html.match(/<video\b[^>]*>/)?.[0];
  assert(player && player.includes(`src="${video}"`), `Missing full film for ${slug}`);
  assert(player.includes("controls") && !/\b(?:muted|autoplay|loop)\b/i.test(player),
    `Expected user-controlled playback for ${slug}`);
  assert(!html.includes(preview), `Hover preview on detail page for ${slug}`);
  assert(!home.includes(video), `Full film on gallery page for ${slug}`);
  if (pins.captions) {
    assert.equal(captions, new URL(pins.captions.url, artwork.assetBase).href);
    assert(player.includes('crossOrigin="anonymous"') || player.includes('crossorigin="anonymous"'), "Captions require CORS");
    assert(html.match(/<track\b[^>]*>/)?.[0].includes(`src="${captions}"`), `Missing captions for ${slug}`);
  }
}
console.log(`Verified ${expected.length} static pages, sitemap, llms.txt and Registry v1`);
