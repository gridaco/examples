---
name: Untitled
slug: film-untitled
description: An empty N4 film with one blank frame.
tags: []
framework: N4
homepage: null
---

# Untitled

An empty N4 film with one blank frame at 1920 × 1080.

## How to open or run

Open this folder in an N4 editor. To check the film from the command line, put the directory containing the [N4 runtime](https://www.npmjs.com/package/@nothing-sdk/n4)'s `n4` executable on your `PATH`. Run these commands from this folder.

```sh
n4 check .
n4 inspect .
```

Tested with N4 0.9.7.

## How it works

N4 requires at least one placement. The [timeline](composition.timeline) places an [empty scene](blank.nothing) on V1 for one frame. The editor takes the project name from the folder.
