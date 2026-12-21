---
name: ncf-feedback
description: Turn production problems in NCF scenes and Nothing films into actionable upstream feedback. Use when investigating a suspected defect, missing capability, or costly authoring workaround, or when asked to draft or file an issue.
---

# NCF feedback

## Start with the artist

Describe one task in the artist’s words. What should they be able to control? What happened instead? For a workaround, trace one ordinary revision. Record what must be rebuilt, what becomes fragile, or what stops being editable. A good render can hide an authoring problem.

## Check the cause

Check the simplest supported workflow against the published tools and relevant documentation. Record the version tested and any uncertainty.

- **Defect.** A supported operation contradicts its contract or breaks a working case. Reduce it to the smallest failing scene or call. Show expected and actual results.
- **Capability gap.** A routine operation is missing or requires repeated mechanical work. Show the workaround, its cost, and one edit that should become easy. Explain what would transfer to another film. Leave the implementation open.
- **Local issue.** If the difficulty comes from the shot or its script, recommend the local fix and stop. Flag unclear documentation separately.

Ask where the work belongs. Can the saved scene express it? Can the SDK author it directly? Does the renderer honor it? Leave the cause open where evidence runs out.

## Prepare the report

Search [Nothing issues](https://github.com/gridaco/nothing/issues) for prior work. Follow the [current templates](https://github.com/gridaco/nothing/blob/main/CONTRIBUTING.md#issues-and-pull-requests). Use **Rendering and behavior** for pixels, playback, CLI or SDK behavior. Use **File formats** when readers need a shared rule for saved data.

Give a concrete title, minimal steps and a pass condition. For motion, point to the frame and say whether to play, scrub or seek. Separate observations from hypotheses. Strip private material.

Return a draft or a matching issue with new evidence. Publish only with explicit authorization. Verify the result and return its link.
