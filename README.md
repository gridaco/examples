# Grida Examples

**[Browse the gallery at grida.co/examples](https://grida.co/examples)** to watch the films, see how they were made, and download editable projects. Choose **Download project**, unzip the archive, and open the timeline listed on the page in Grida Film.

Try the match cut in [Tom Tom](https://grida.co/examples/film-tom-tom), the alternate endings in [Stellar Parallax](https://grida.co/examples/film-stellar-parallax), or the moving mask in [Grida Logo Motion](https://grida.co/examples/film-grida-logo-motion).

## Registry v1

Use the [JSON catalog](https://grida.co/examples/registry/v1/index.json) to list published examples in an app, CLI, or agent. Film is the first supported project type. Each entry links to the thumbnail, full film, and project ZIP. Its `entrypoint` tells you which timeline to open.

The [registry guide](https://grida.co/examples/llms.txt) explains how to resolve asset URLs, verify downloads, and install a project. Use the [JSON Schema](https://grida.co/examples/registry/v1/schema.json) to validate the catalog.

## Project types

This repository contains standalone projects you can open, study, and adapt with Grida FX, Film, and Canvas.

To explore one technique at a time, see the [Nothing films](https://github.com/gridaco/nothing/tree/main/runtime/examples) and [NCF scenes](https://github.com/gridaco/nothing/tree/main/ncf/examples).

| Type | Project |
| --- | --- |
| `fx` | Workflow examples for [gridaco/fx](https://github.com/gridaco/fx). |
| `film` | Film projects using [Nothing](https://github.com/gridaco/nothing). |
| `canvas` | Design projects using [dotcanvas](https://grida.co/dotcanvas). |

## Repository layout

| Path | Purpose |
| --- | --- |
| `<type>-<name>/` | Standalone examples named in lowercase kebab-case |
| [www/](www/README.md) | Static gallery, agent guide and JSON pins for Tigris downloads and media |
| [registry/](registry/README.md) | Catalog validation, publishing and cleanup |
| [registry/film/](registry/film/README.md) | Film packaging, encoding, stills and media checks |

Run `bun --no-env-file install --frozen-lockfile` and `bun run dev:www` to preview the website at [localhost](http://127.0.0.1:3102/examples). Use [the release checks](registry/README.md#checks-before-release) before publishing.

See [Contributing](CONTRIBUTING.md) to add an example.
