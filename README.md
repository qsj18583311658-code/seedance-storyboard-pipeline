# Seedance Storyboard Pipeline

`seedance-storyboard-pipeline` is a Codex skill that turns a script file or a
natural-language creative brief into a Seedance pre-production package.

It can help with:

- Parsing `.md`, `.txt`, `.csv`, `.tsv`, `.xlsx`, and `.xls` script sources.
- Analyzing a brief into shot-by-shot scripts, characters, products, scenes, and
  visual reference requirements.
- Asking for product, person, character, or scene reference assets before
  finalizing the visual plan.
- Creating multi-panel storyboard prompts for image generation.
- Producing Chinese Seedance / 即梦 prompts.
- Automatically splitting videos longer than 15 seconds into multiple Seedance
  segments for extension and stitching.

## Compatibility

For now, this skill is only compatible with Codex.

## Install

Copy this folder into your Codex skills directory:

```bash
cp -R seedance-storyboard-pipeline ~/.codex/skills/
```

Then invoke it explicitly:

```text
Use $seedance-storyboard-pipeline to turn my script into shots, storyboard prompts, and Seedance prompts.
```

## Contributions

This repository is open for updates and branches. Improvements to storyboard
schemas, parsing logic, Seedance prompt templates, and real production examples
are welcome.
