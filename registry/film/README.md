# Film delivery

Grida Examples serves short films directly from `examples.grida.co` on Tigris. The player streams one progressive 1080p MP4. Keep the best approved master separately so future exports avoid repeated lossy encoding. The publishing commands work on a local file and never start a Nothing render.

## Delivery guidelines

| Asset | Format | Target |
| --- | --- | --- |
| Detail film | 1920 × 1080 H.264, yuv420p, fast-start MP4, source frame rate | Up to 5 minutes. Aim for 2–3.5 Mbps overall on detailed films, about 15–27 MB per minute. Simpler scenes can use less. |
| Sound | Stereo AAC at 48 kHz, 128 kbps | Omit the track for silent films. |
| Optional embedded subtitles | Keep the original SRT in the source project and embed it in the MP4. | Verify cue text and timing against the source. |
| Poster and stills | 1440 × 810 lossy WebP, quality 82 | Up to 150 KB each |
| Hover preview | 960 × 540 H.264, yuv420p, silent, fast-start MP4 | Up to 5 seconds and 500 KB. Pick a representative shot that loops well. |

Budget for sustained playback as well as download size. A busy scene can drain the buffer even when the average looks good. The encoder uses x264 medium at CRF 23 with a 3,500 kbps video rate limit and a 7,000 kbit buffer. Its maximum keyframe interval is four seconds. Short bursts can exceed the rate limit.

The validator warns above 3.6 Mbps overall (27 decimal MB/min), 6 Mbps in a sliding two-second window across all streams, or the image and preview size targets. Review warnings on a slower connection before publishing. Check for lost texture, banding, broken lettering and motion artifacts at full size. Start playback, seek, toggle captions and listen to the complete mix. Preserve the master if a shot needs more detail.

Wrong dimensions, frame timing, stream layout, duration, missing fast start, mismatched captions and decode errors stop preparation. The current profile covers 16:9 films at integer frame rates. Supply a 1080p master with the intended frame rate. The tool takes the first video and, for sound films, the first audio track. Keep working audio and private guide tracks out of that input.

## Prepare locally

Use Bun 1.4.0 and run `bun --no-env-file install --frozen-lockfile` at the repository root. Install FFmpeg and FFprobe with libx264 and AAC support. Gallery generation also needs `cwebp` or FFmpeg’s libwebp encoder. The initial release was checked with FFmpeg 9.1 and Tigris CLI 3.16.0.

1. Follow the example’s README to render an approved master with released tools. Confirm the intended cut, audio, credits, captions and distribution rights.
2. Set the frame count, rate, silent flag and optional project-relative English SRT path (`subtitleSource`) in [config.ts](config.ts). Stills use zero-based frame numbers. Preview ranges include the start frame and exclude the end frame.
3. From the repository root, supply the master path explicitly.

```sh
bun run registry prepare film-tom-tom /path/to/master.mp4
bun run registry publish-video film-tom-tom
```

Preparation writes `.media/film-tom-tom/film.mp4` and a local receipt. It reuses an existing encode when the master, encoding settings, caption source, FFmpeg version and output checksum still match. The second command is an offline dry run. It decodes the complete film, checks presentation timestamps and audio length, compares any embedded subtitles against the source, verifies the receipt and prints the proposed film URL. Review the prepared file before using `--apply`.

### Refresh artwork when the cut changes

```sh
bun run registry gallery film-tom-tom /path/to/master.mp4
```

This writes validated WebP frames and the silent clip to the ignored `.media/film-tom-tom/gallery/` folder. Review them locally. [Publishing the project](../README.md#publish-installable-projects) uploads these files to Tigris. Each cover and preview is pinned in the catalog. Detail stills and the optional browser WebVTT track are pinned in [artwork.json](../../www/public/artwork.json). The browser track is generated from the selected Git revision’s SRT. Keep generated media out of `www/`.

A clean checkout can reuse the deployed pins when the film digest and selected frames are unchanged. Run `gallery` again for a new cut. Run `bun run registry check-gallery` after publication to validate both pin files offline.

## Publish to Tigris

Use a Tigris CLI profile with write access to the Grida `grida-examples` bucket. Keep credentials outside Git and the website build. The bucket must serve public reads through `examples.grida.co` with GET, HEAD, byte ranges and wildcard CORS.

```sh
bun run registry publish-video film-tom-tom --apply
bun run check:registry
bun run check:registry --full
```

Pass multiple prepared slugs before the final `--apply` to publish a batch. Run one publisher at a time. The command checks every candidate before uploading. Only a public 404 triggers an upload. Each full film pin contains `videoSha256` and `bytes`. The publisher serves one MP4 at `assets/<hash>/film.mp4` with a one-year immutable cache policy. The [website](../../www/README.md#browser-captions) references a separate browser caption track on Tigris when needed. Existing objects are verified and reused.

The publisher checks the public size, caching, MIME type, CORS and an HTTP 206 range response. It streams each object through SHA-256 before updating all requested entries in [releases.json](releases.json) together. If verification fails, the current releases stay in place. Retry the command to reuse any completed uploads. The standalone `check:registry` checks public headers and ranges for all catalog artifacts and pending films. Add `--full` for checksums.

Next, [publish the project and catalog](../README.md#publish-installable-projects). Review all release pins and artwork together. Keep masters, local receipts and full MP4s outside Git. For a new example, add the published slug to the [website selection](../../www/src/lib/films.ts), choose a cover and link the correct source revision. To roll back, check that the prior objects still exist, restore the release entries from Git and rebuild the site. If pruning removed an object, restore it in Tigris first or republish it from the master.
