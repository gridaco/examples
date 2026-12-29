# Grida Examples

## Find a published example

Start with the [gallery at grida.co/examples](https://grida.co/examples) for film previews, walkthroughs, and editable project downloads. The [Registry v1 catalog](https://grida.co/examples/registry/v1/index.json) lists the published subset of this repository. Use the full example ID, such as `film-tom-tom`, to look up a project.

See the [registry guide](https://grida.co/examples/llms.txt) and [JSON Schema](https://grida.co/examples/registry/v1/schema.json) for the catalog format and installation steps. Resolve artifact URLs against the catalog's `assetBase`, verify the project ZIP, and open the declared `entrypoint` after extraction.

## Work in this repository

Read the root [README](README.md) for the project types and [CONTRIBUTING.md](CONTRIBUTING.md) for naming and layout.

See the [website README](www/README.md) for the gallery and the [registry README](registry/README.md) for publishing projects and media.

When adding or revising repository skills, read the [skill doctrine](.agents/skills/doctrine.md) and check the [skill index](.agents/skills/AGENTS.md) for existing coverage.

Treat each top-level example as a standalone project. Before changing an example, read its README and any local AGENTS.md. Keep example-specific changes inside its folder.

Use the [upstream projects](CONTRIBUTING.md#example-ownership) for focused demonstrations and engine fixes. For films, see [Nothing's film authoring guide](https://github.com/gridaco/nothing/blob/main/runtime/llms.txt). When working across repositories, follow each repository's instructions and run its checks there.

Use released tools by default. Only use a local build when explicitly selected. Never infer a checkout from the folder layout. Verify samples against a published release before merging and record the tested versions in each sample's README.
