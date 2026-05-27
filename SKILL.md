---
name: seedance-storyboard-pipeline
description: >
  Build a full Seedance pre-production pipeline from a user-uploaded script file
  (.md, .xls, .xlsx, .csv, .tsv) or a natural-language creative brief. Use when
  the user wants AI to analyze a script or idea into shot-by-shot storyboards,
  character settings, product/person/scene reference requirements, multi-panel
  storyboard image prompts or generated boards, and segmented Seedance 2.0 video
  prompts. Trigger for requests mentioning Seedance, 即梦, 分镜脚本, 多宫格故事板,
  脚本转分镜, xls脚本, md脚本, 人物设定, 场景设定, 产品图, 参考图, or videos longer
  than 15 seconds that need automatic multi-segment prompts.
---

# Seedance Storyboard Pipeline

Turn a script file or loose creative idea into a production-ready package:
script analysis, shot list, characters, scenes, asset requests, storyboard board
prompt or generated image, and Seedance prompts split into safe 15-second segments.

## Workflow

1. **Collect source material**
   - If the user uploaded `.md`, `.txt`, `.csv`, `.tsv`, `.xlsx`, or `.xls`, run:
     `scripts/parse_story_source.py <file> --max-rows 200`
   - If old binary `.xls` parsing fails because no Excel engine is installed, ask
     the user to export the file as `.xlsx` or `.csv`; continue from any text they
     can provide in the meantime.
   - If no file exists, use the user's natural-language brief as source material.
   - If duration, aspect ratio, platform, product role, or style is missing, infer a
     conservative default and state the assumption in the output.

2. **Ask for visual references before finalizing visuals**
   - Ask whether the user has product images, character/person reference images,
     scene/environment references, logos, or existing brand visuals to upload.
   - Do not block progress if the user says no or wants pure text-to-video.
   - Assign uploaded assets with Seedance-style labels: `@图片1` to `@图片9`,
     `@视频1` to `@视频3`, `@音频1` to `@音频3`.
   - Keep the mixed-media asset count under 12.

3. **Analyze into production settings**
   - Extract or invent only what is needed: title, core hook, duration, aspect ratio,
     genre, target viewer, characters, product/brand role, scene environments,
     visual style, color palette, emotional curve, sound design, and constraints.
   - For commercial/product videos, make the product visible in the first segment
     unless the user's story explicitly requires a delayed reveal.
   - For character-driven work, define consistent anchors: face, hair, outfit,
     silhouette, props, voice or speaking style, and emotional arc.

4. **Create the shot script**
   - Split the story into shots with time ranges, visual action, camera movement,
     subject movement, emotion, sound, transition, continuity notes, and reference
     asset usage.
   - Keep individual generated video segments at or below 15 seconds.
   - If total duration exceeds 15 seconds, automatically create segment prompts
     using the long-video rules below.

5. **Storyboard image generation**
   - First produce a concise multi-panel storyboard prompt.
   - If image generation is available and the user wants the board generated, call
     the image generation capability with the board prompt.
   - Use short labels in the image board; put full notes in Markdown. Generated
     images often render long Chinese text poorly.

6. **Output Seedance prompts**
   - Write all Seedance prompts in Chinese.
   - Include `@图片N/@视频N/@音频N` references exactly as assigned.
   - Include negative constraints: no subtitles, no watermark, no logo unless the
     logo is intentionally supplied, no storyboard frame borders or panel labels in
     final video.
   - For each segment, repeat style, character, product, and environment locks.

## Long-Video Rules

Seedance single generation is capped at 15 seconds. For any request over 15 seconds:

- 16-30 seconds: split into 2 segments.
- 31-45 seconds: split into 3 segments.
- 46-60 seconds: split into 4 segments.
- Over 60 seconds: split by scene or act, then create 15-second-or-shorter segments.

Use this segment pattern:

- Segment 1: normal generation prompt.
- Segment 2+: video extension prompt beginning with `将@视频1延长X秒`.
- Each extension segment must describe the previous segment's end frame and include
  a 0.8-1.5 second bridge beat before major action changes.

Repeat these locks in every segment:

```text
全片保持统一视觉风格，风格不漂移，色调与质感前后一致。
同一角色保持一致五官、身份、服装和发型，不变脸、不换人。
同一场景保持一致环境、光线、背景与空间关系，不突然切换。
禁止出现字幕、无关文字、LOGO、水印、分镜边框、箭头和说明文字。
```

## Storyboard Board Rules

Default board format:

- 16:9 production planning board unless the user needs vertical social output.
- 6 panels for 10-15 seconds, 8-9 panels for 16-30 seconds, or multiple boards for
  longer projects.
- Include a compact title strip, character/product reference zone, environment zone,
  shot grid, motion arrows, and short shot labels.
- Use visual continuity: same character identity, same product form, matching screen
  direction, and consistent lighting.

For generated images, prefer:

```text
电影分镜故事板，多宫格构图，统一角色和场景，清晰镜头编号，短标签，
电影剧照质感，专业 storyboard planning board，干净分区，避免长段文字。
```

## Output Order

Use this order unless the user asks for a narrower deliverable:

1. **素材清单与上传建议**: list required and optional product/person/scene assets.
2. **项目设定**: title, duration, ratio, style, world, character, product, scene, sound.
3. **分镜头脚本**: Markdown table with time range and shot details.
4. **多宫格故事板提示词**: prompt for image generation.
5. **Seedance 提示词**: one prompt for <=15 seconds, or segmented prompts for >15 seconds.
6. **执行顺序**: upload assets, generate storyboard/keyframes, generate video segments,
   extend or splice, then edit sound/color if needed.

For exact schemas and prompt skeletons, read [output-templates.md](references/output-templates.md).

## Related Seedance References

When deeper Seedance constraints are needed, read the existing Seedance references:

- `../seedance/references/platform-specs.md` for platform limits.
- `../seedance/references/long-video-strategy.md` for extension and stitching.
- `../seedance/references/image-generation.md` for role sheets and first-frame images.
- `../seedance/references/camera-codec.md` for precise camera movement language.
- `../seedance/references/aesthetic-constraints.md` for commercial-grade style locks.
