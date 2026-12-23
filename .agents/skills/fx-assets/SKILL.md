---
name: fx-assets
description: Generate images, video clips, audio, 3D models and other media for an example with Grida FX, mostly through one `grida fx call`. Use when a project needs reference art, a texture, a sound or placeholder media and no suitable file exists. FX is optional and may not be installed.
---

# FX assets

Grida FX generates media from the command line. It is an optional aid. Every example should open and play without it.

## Decide what the file is for

Generate references, textures, plates, sound and placeholders. A generated picture arrives flat. Draw anything that must move or stay editable [in the scene](../ncf-authoring/SKILL.md).

## Check the machine

```sh
grida fx --version
grida fx doctor
```

`doctor` marks the routes this machine can use as `servable`. If the command is missing, `npx grida fx` works without a global install. Ask before installing FX or setting up a provider. Without it, use a supplied file or a placeholder and say what is missing.

## Make one asset

Run from the example's folder. Preview the route and cost first.

```sh
grida fx call image.generate --route MODEL@PROVIDER --prompt "A brass compass icon" --dry-run
```

Show the forecast and agree on a spending limit. Then replace `--dry-run` with `--live --max-usd LIMIT --out art/compass.png`. A subscription route forecasts $0 but uses the person's plan, so ask there too.

`call` makes still images and text-to-video clips. Audio, 3D and work from an existing image need a one-step workflow file. Start from the [media guide](https://github.com/gridaco/fx/blob/main/docs/guide/call.md).

## Keep the result

View or play the file where it will be used, at its final size. Commit the chosen file. Record its prompt, route and FX version in the example's README. Add `/runs/` and `/.fx/` to the example's `.gitignore`.

## Learn more

- [Providers and keys](https://github.com/gridaco/fx/blob/main/docs/guide/13-providers.md)
- [FX reference for agents](https://grida.co/fx/llms.txt)
- [Upstream FX skill](https://github.com/gridaco/fx/tree/main/skills/grida-fx) for authoring workflows, such as an `fx-*` example
