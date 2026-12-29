# Grida Examples registry

The [website](../www/README.md) serves the [catalog](../www/public/registry/v1/index.json), [JSON Schema](../www/public/registry/v1/schema.json) and [consumer guide](../llms.txt). The registry publisher builds the downloadable projects and uploads immutable artifacts to `examples.grida.co`. The website, CLI and Desktop can use the same catalog.

## Release workflow

1. Select the project and cut in [film/config.ts](film/config.ts). Follow the [Film delivery guide](film/README.md) to prepare and publish the 1080p video and generate the stills and hover clip.
2. Build a clean project and run the registry publisher below. Check the ZIP before using `--apply`.
3. Run `bun run verify` and `bun run check:registry --full`. Commit the release pins, catalog and gallery changes together. Deploy the website and compare the live catalog to the committed file.
4. Run [cleanup](#prune-unused-artifacts) separately on a persistent publisher.

Use Bun 1.4.0 with `bun --no-env-file install --frozen-lockfile` at the repository root. Run `bun run registry --help` to list commands. Keep the ignored `.media/` directory between releases for prepared files, receipts and cleanup state. Keep your original master outside each project's prepared output folder.

## Publish installable projects

Packaging requires Python 3.11 or newer, Git, FFmpeg and a released Nothing binary. To upload, use a Tigris profile with write access to the `grida-examples` bucket. Keep credentials outside Git and the website build.

Use a clean staging directory outside this checkout. Select the same commit and cut used to prepare the approved render. Build with the dependencies pinned in [Tom Tom](../film-tom-tom/README.md) and [Passenger 04C](../film-stellar-parallax/passenger-04/README.md). Install those Python environments outside the staging directory. For this release both projects use Python 3.12, Node 24 or newer and Nothing 0.9.10 on Apple silicon. Set `TOM_PYTHON` and `PASSENGER_PYTHON` to the two absolute interpreter paths.

```sh
rev=403e0fa05eaeee5528f4c625ee1185f7253978e3
stage=$(mktemp -d)
npm install --prefix "$stage/tools" libnothing@0.9.10
export NOTHING_BIN="$stage/tools/node_modules/@nothing-sdk/runtime-darwin-arm64/native/nothing"

git archive "$rev" film-tom-tom | tar -x -C "$stage"
(cd "$stage/film-tom-tom" && PYTHON="$TOM_PYTHON" tools/setup.sh)

mkdir "$stage/film-stellar-parallax"
git archive "$rev:film-stellar-parallax/passenger-04" | tar -x -C "$stage/film-stellar-parallax"
(cd "$stage/film-stellar-parallax" && "$PASSENGER_PYTHON" -B build.py && "$PASSENGER_PYTHON" -B check_drawing.py)

bun run registry publish "$rev" "$stage"
```

The publisher takes checked-in sources and licenses directly from the given commit and verifies the staged authoring sources against that revision. Logo Motion needs no staging. [film/package.py](film/package.py) selects the generated files, sorts paths, fixes ZIP timestamps and modes, and inserts a quick-start note into each packaged README. It checks the timeline format, frame count and missing fonts on a fresh extraction using the released runtime. Tom Tom includes scenes referenced by the timeline and cover. Passenger 04C includes its tracked assets and the [reviewed generated files](film/passenger-04.files). Update this list alongside any changes to the build outputs. Unexpected files stop packaging. Review `.media/registry.json`, the contents of each `.media/<slug>/project.zip` and representative renders. Verify that no private tracks, absolute file references or local caches have entered the generated files.

```sh
bun run registry publish "$rev" "$stage" --apply
bun run check:registry --full
bun run verify
```

To update only one example, put its ID after the staging directory in both commands, before `--apply`. The second pass must reproduce the reviewed catalog before it can upload anything. The publisher verifies every ZIP, thumbnail, preview and film on the public host, then atomically replaces the local catalog. An interrupted release leaves the previous catalog intact. Commit the catalog alongside the release pins and artwork, then deploy the website. The site and registry use the same cover, preview, project ZIP and film. Browser captions stay with the website.

## Prune unused artifacts

The prune command protects the union of the live [standalone registry](https://grida-examples.vercel.app/examples/registry/v1/index.json), the local catalog, and [pending films](film/releases.json). A missing or malformed live registry blocks cleanup. Supply any extra deployment to protect with `--deployed`, for example when rolling back. A snapshot cannot replace the live check.

```sh
bun run registry prune
bun run registry prune --deployed /path/to/extra/index.json
bun run registry prune --apply
```

The first applied scan that sees an unused artifact starts a **seven-day grace period**. A later applied scan may delete it after 168 hours without a reference. An observed reference or re-upload resets its timer. Shared artifacts stay live while any release uses them.

Only `project.zip`, `thumbnail.webp`, `preview.mp4` and `film.mp4` under `assets/<64 lowercase hex digits>/` are managed. The tool rejects empty or incomplete local catalogs and missing live objects. Before deleting, it checks the pending film headers and ranges, repeats the paginated inventory and rechecks live and local references. It uses normal Tigris deletion. The bucket currently provides 90 days of soft-delete recovery. Deleted URLs can stop working immediately, including for old embeds.

Run `--apply` periodically on one persistent publisher. Keep `.media/prune.json` between runs, including on CI runners. Losing the file starts a new grace period. Dry runs never advance timers or delete objects. Publishing and pruning share a lock within a checkout. Serialize jobs across machines. If a job is interrupted, confirm that no writer is active before clearing a stale `.media/publisher.lock` directory.

## Checks before release

Run `bun run verify` for local type checks, unit tests, gallery validation and the static build. It requires Bun, Node.js, Python 3.11+, FFmpeg with libx264, FFprobe, and either cwebp or the FFmpeg libwebp encoder. It needs no GPU or Tigris credentials. Run `bun run check:registry` separately to check the public CDN, adding `--full` to stream and verify every artifact's SHA-256.
