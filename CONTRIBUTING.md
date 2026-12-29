# Contributing

1. Add one top-level folder per example. Use `fx-<name>/`, `film-<name>/`, or `canvas-<name>/` with a descriptive lowercase kebab-case name.
2. Keep project files, assets, credits, and licenses together in that folder. Write a `README.md` that explains how to run the project, why you made key choices, and what readers can try changing.
3. Test the folder on its own with the latest public release of the tools it needs. Record the versions you tested in the README.

For gallery releases, follow the [film delivery guidelines](registry/film/README.md). Keep full exports out of Git and use the dry run to verify the prepared media before publishing. Build installable projects from a reviewed source revision and follow the [registry workflow](registry/README.md#publish-installable-projects) before deploying the website.

## Working with upstream projects

You can develop a sample alongside a local engine checkout. Select the local build explicitly and keep machine-specific paths and dependency overrides out of the project.

To check a film with a locally built [Nothing CLI](https://github.com/gridaco/nothing/tree/main/runtime), set `NOTHING_BIN` to the executable's absolute path and run `"$NOTHING_BIN" check .` from the film folder.

If the sample needs an unreleased feature, keep it on a branch or in a draft pull request. Before merging, run the documented steps with the published release and no local overrides.

If a sample exposes an engine bug, reduce it to a small case in the upstream project. If an upstream demonstration grows into a complete sample, develop it here and link back to the original.

## Example ownership

The upstream maintainers author and maintain the examples for their project.

| Example folders | Upstream maintainers |
| --- | --- |
| `fx-*/` | [FX](https://github.com/gridaco/fx) |
| `film-*/` | [Nothing](https://github.com/gridaco/nothing) |
| `canvas-*/` | [dotcanvas in gridaco/grida](https://github.com/gridaco/grida/tree/main/packages/dotcanvas) |

Start from an upstream example when one exists. Link to its source in the example README so future updates can be traced. For a new example, coordinate with the upstream maintainers before opening a pull request. Ask them to review format-specific changes.

The examples repository maintainers receive GitHub review requests and coordinate upstream review.

## Example README template

Copy [TEMPLATE.md](TEMPLATE.md) into the example folder as `README.md` and replace the sample values.

- `name` is the display name.
- `slug` matches the full folder name, including the type prefix.
- `description` is a one-sentence summary.
- `tags` is a list of lowercase keywords. Use `[]` when there are none.
- `framework` names the primary tool or framework, such as `FX`, `Nothing`, or `dotcanvas`.
- `homepage` is the example's public URL. Use `null` when there is no public page.
