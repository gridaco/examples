# Grida Examples

Standalone projects you can open, study, and adapt with Grida FX, Film, and Canvas. Our goal is to pair each finished project with a walkthrough of the techniques and design choices behind it.

To explore one technique at a time, see the [Nothing films](https://github.com/gridaco/nothing/tree/main/runtime/examples) and [NCF scenes](https://github.com/gridaco/nothing/tree/main/ncf/examples).

| Type | Project |
| --- | --- |
| `fx` | Workflow examples for [gridaco/fx](https://github.com/gridaco/fx). |
| `film` | Film projects using [Nothing](https://github.com/gridaco/nothing). |
| `canvas` | Design projects using [dotcanvas](https://grida.co/dotcanvas). |

[Browse the examples](https://grida.co/examples), read the [registry guide](https://grida.co/examples/llms.txt) or inspect the [catalog](https://grida.co/examples/registry/v1/index.json) and [schema](https://grida.co/examples/registry/v1/schema.json). Each published Film project includes a ready-to-open timeline.

## Repository layout

| Path | Purpose |
| --- | --- |
| `<type>-<name>/` | Standalone examples named in lowercase kebab-case |
| [www/](www/README.md) | Static gallery, agent guide and JSON pins for Tigris downloads and media |
| [registry/](registry/README.md) | Catalog validation, publishing and cleanup |
| [registry/film/](registry/film/README.md) | Film packaging, encoding, stills and media checks |

Run `bun --no-env-file install --frozen-lockfile` and `bun run dev:www` to preview the website at [localhost](http://127.0.0.1:3102/examples). Use [the release checks](registry/README.md#checks-before-release) before publishing.

See [Contributing](CONTRIBUTING.md) to add an example.
