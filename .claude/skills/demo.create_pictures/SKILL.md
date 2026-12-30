---
description: Generate image prompts per storyboard slide and write them to a prompt file
model: haiku
argument-hint: "<STORYBOARD>"
---

# Goal
- Given the text of a storyboard for a presentation, generate an image prompt
  for each slide and save the result to `<OUTPUT_FILE>`
  - `<OUTPUT_FILE>` is `tmp.demo.create_pictures.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` comes from `<STORYBOARD>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`

# Workflow

## Generate Image Prompts
- For each slide, write a prompt in this format, with `<DESCRIPTION>` filled in:
  ```verbatim
  CHARACTERS
  <DESCRIPTION>

  STYLE ANCHOR:
  Clean, modern vector-illustration style, flat colors, soft gradients, consistent
  lighting, no harsh shadows, slightly rounded shapes, minimal detail, professional
  corporate look, designed for a slide deck, white background, high contrast, 16:9
  aspect ratio, no text, no watermark.

  SETTINGS:
  - No photorealistic elements or textures
  - No slide titles, headers, or explanatory text blocks
  - No decorative elements that don't serve the concept
  - No complex scenes with many small details
  - Minimize the number of distinct elements (5-7 maximum per image)

  CAMERA: Medium shot, straight-on.
  ```

## Create the Output File
- Write the prompts to `<OUTPUT_FILE>`, for use with this command:
  ```bash
  > ./helpers_root/dev_scripts_helpers/documentation/generate_images.py \
     -i <OUTPUT_FILE> \
     --dst_dir <OUTPUT_FILE>.figs
  ```

# Verification
- [ ] The output file is
      `tmp.demo.create_pictures.<INPUT_REF>.md` in the current dir
- [ ] Confirm `<OUTPUT_FILE>` has one prompt per storyboard slide
- [ ] Confirm each prompt follows the CHARACTERS / STYLE ANCHOR / SETTINGS /
      CAMERA format
- [ ] Run `generate_images.py` against `<OUTPUT_FILE>` and confirm it succeeds
