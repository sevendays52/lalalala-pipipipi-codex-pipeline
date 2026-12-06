# Contributing

For a rendering issue, include the command, motion ID, and the frame or timestamp you observed. For an artwork issue, include the pose or overlay ID and describe what should change. Keep additional source clips, generated artwork, and renders in the local directories listed in the [project layout](docs/README.md#project-layout).

## Updating translations

The [default preset](presets/lalalala-pipipipi.json) contains the Korean instructions. Update the English, Japanese, and Simplified Chinese [catalogs](locales/) when changing a pose description, motion direction, or overlay instruction. Each catalog uses the same motion, pose, and overlay IDs as the preset.

Use the [root Korean README](README.md) as the source for the other language versions. Keep the section order, prompt, output table, captions, and credits aligned. If a command or workflow changes, update the corresponding example in each guide and check the [language index](docs/README.md).

Run the language checks from the project root. They use the shipped presets and catalogs and can run without the local media.

```sh
uv run --with pillow --with filelock python -m unittest discover -s tests
```
