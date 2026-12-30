# Grida Examples website

[Grida Examples](https://grida.co/examples) is a separately deployed Next.js site following the [Grida FX](https://github.com/gridaco/fx/tree/main/www) setup. The static export includes the gallery, one page per selected film, a sitemap, an agent guide and the installable project registry.

## Develop

From the repository root with Bun 1.4.0 and Node.js 20.9 or newer, run

```sh
bun --no-env-file install --frozen-lockfile
bun --no-env-file run dev:www
```

Open <http://127.0.0.1:3102/examples>. The website reads README metadata and committed JSON pins. Browsers load media from Tigris. The static build runs offline. Development and production builds need no GPU, Nothing installation or storage credentials.

## Check and preview

```sh
bun --no-env-file run check:www
bun --no-env-file run test:www
bun --no-env-file run build:www
bun --no-env-file run preview:www
```

The build checks the exported pages, including the full player, caption links, project downloads, CLI commands, canonical links, sitemap and `llms.txt`. The preview serves `www/out/` with the same path prefix as production. Use `PORT=3103` to run it alongside the development server.

## Content

The gallery, detail navigation, guide and root README follow the [registry catalog](public/registry/v1/index.json) in array order. To reorder them, edit [order.yml](../registry/order.yml) and run `bun run sync:gallery` from the repository root. See [gallery order](../registry/README.md#gallery-order) for the fallback rules.

Run `bun run readme` to refresh just the three-column thumbnail gallery after changing metadata or publishing new pins. The generator preserves text outside the gallery markers. `bun run test:www` and `bun run verify` flag a stale README.

[Film page copy](src/lib/films.ts) is keyed by example ID. The site reads each project's name, slug and description from README front matter and links to its build instructions at the pinned source revision. The [film configuration](../registry/film/config.ts) supplies frame numbers, shot descriptions, entry points and preview ranges. The export check compares the registry with [published films](../registry/film/releases.json) and the [website artwork pins](public/artwork.json).

The static export contains no example media. All images, movies, previews, ZIPs and browser captions use direct content-addressed URLs on `examples.grida.co`. The [catalog](public/registry/v1/index.json) pins the thumbnail, preview, film and project for each entry. The website-only [artwork manifest](public/artwork.json) pins the other WebP frames by zero-based frame number and any English WebVTT track. The publisher and pruning tool read both manifests. No browser fetch of the manifests is required to render a page.

The WebP images are 1440 × 810. The silent 960 × 540 H.264 clips use Tom Tom frames 57–153, Passenger 04C frames 306–391 and the 95 frames of Logo Motion. The gallery plays a preview on mouse hover or keyboard focus unless reduced motion is enabled.

The [Grida mark](public/brand/LICENSE.txt) uses the same 20px size and container as FX and links to Grida home. Header and footer links use absolute destinations outside the site. Only internal navigation uses Next.js routing.

## Full films

The detail player streams from the Tigris bucket at `examples.grida.co` on demand. The browser can preload metadata, seek, adjust volume and enter fullscreen. Selecting a still pauses playback and preserves the playhead. **Open MP4** opens the optimized 1080p stream in a new tab.

The initial releases use the picture from the Tom Tom and Passenger 04C review exports with audio from the [pinned projects](https://github.com/gridaco/examples/tree/403e0fa05eaeee5528f4c625ee1185f7253978e3). Tom Tom uses the continuous score. Passenger 04C mixes the train and score through frame 4023, then ends in silence. Its 50 English cues are embedded in the MP4. Logo Motion uses a silent Nothing 0.9.10 export.

### Browser captions

Stellar Parallax carries embedded English subtitles in its MP4. For browsers that cannot read the embedded track, the publisher converts the [source SRT](../film-stellar-parallax/passenger-04/English.srt) at the selected commit to WebVTT and publishes it to Tigris. The player uses anonymous CORS to load the track. The install catalog stays independent of this browser-specific file.

### Update a film

Follow the [Film delivery guide](../registry/film/README.md) to prepare, check and publish a film. The website build never renders or uploads films. Run the [registry publisher](../registry/README.md#publish-installable-projects) to update the selected film’s project and media pins.

## Registry

- [Catalog](https://grida.co/examples/registry/v1/index.json) lists the published examples with direct artifact references. The same catalog powers the project download and film player on each detail page.
- [Schema](https://grida.co/examples/registry/v1/schema.json) validates the wire format. The [validator](../registry/catalog.ts) also checks unique IDs, paths, hashes and sizes.
- [Guide](https://grida.co/examples/llms.txt) combines the [root llms.txt](../llms.txt) with each film’s link, `grida init --example <id>` command and entrypoint. The detail pages use the same registry IDs and keep a direct ZIP download for users whose [Grida CLI](https://grida.co/docs/cli#install) lacks `init`.

The site needs no runtime registry API. The catalog, schema and guide revalidate independently of immutable CDN artifacts.

## Hosting

The [grida-examples Vercel project](https://vercel.com/grida/grida-examples) deploys from `main` with the Next.js preset and `www` as its root. The build reads the workspace lockfile, media configuration and releases, film READMEs and top-level `llms.txt` from outside `www`. [The build filter](scripts/ignore-build.sh) includes those inputs and skips unrelated changes.

The main [Grida app](https://github.com/gridaco/grida/blob/main/editor/next.config.ts) routes [`/examples`](https://grida.co/examples) and its nested pages to this deployment. Use the same `/examples` prefix when checking a preview. The [sitemap](https://grida.co/examples/sitemap.xml) lists the public gallery and film URLs.
