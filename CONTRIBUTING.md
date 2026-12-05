# Contributing

1. Add one top-level folder per example. Use `fx-<name>/`, `film-<name>/`, or `canvas-<name>/` with a descriptive lowercase kebab-case name.
2. Keep project files and assets inside that folder. Add a short `README.md` that explains what the example shows, how to open or run it, and any required tools or versions.
3. Open or run the example using those instructions before submitting it.

## Example ownership

The upstream maintainers author and maintain the examples for their project.

| Example folders | Upstream maintainers |
| --- | --- |
| `fx-*/` | [FX](https://github.com/gridaco/fx) |
| `film-*/` | [N4 in gridaco/nothing](https://github.com/gridaco/nothing) |
| `canvas-*/` | [dotcanvas in gridaco/grida](https://github.com/gridaco/grida/tree/main/packages/dotcanvas) |

Start from an upstream example when one exists. Link to its source in the example README so future updates can be traced. For a new example, coordinate with the upstream maintainers before opening a pull request. Ask them to review format-specific changes.

The examples repository maintainers receive GitHub review requests and coordinate upstream review.

## Example README template

Copy [TEMPLATE.md](TEMPLATE.md) into the example folder as `README.md` and replace the sample values.

- `name` is the display name.
- `slug` matches the full folder name, including the type prefix.
- `description` is a one-sentence summary.
- `tags` is a list of lowercase keywords. Use `[]` when there are none.
- `framework` names the primary tool or framework, such as `FX`, `N4`, or `dotcanvas`.
- `homepage` is the example's public URL. Use `null` when there is no public page.
