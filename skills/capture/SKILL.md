---
name: capture
description:
  Use when asked to capture a web page, article, video or podcast as an unprocessed note in the
  kasten.
---

# Capture

Saves a source as a summarised note in `C:\Projects\agents\kasten\capture\`, with its content images
next to it.

## Paths

- `<skill>`: this skill's folder.
- `<scratch>`: `C:\Projects\agents\kasten\scratch\`, for working files. The user clears it.

## Steps

1. Read the source file for the input:
   - Web page, or a saved `.html` or `.mhtml` file: `sources/web.md`.
   - Podcast or video: `sources/audio.md`.
   - Video, when the user says the visuals matter: `sources/video.md`.
2. Extract the source into `<scratch>`, as that file says. Pick the slug from the title, and if
   `capture/<slug>.md` exists, ask before going on.
3. Summarise it with the `summarizer` agent. It can't write files, so it returns Markdown. Give it
   the extracted file's path, the title, author, outlet and URL, and this:

   > Keep image references (`![](...)`), with their paths as written, for figures that carry
   > content, such as diagrams, charts and slides. Put each in the section it illustrates. Drop
   > logos, avatars, banners, counters and decorative images. Take spellings of names from the
   > title, since transcripts mishear them.

4. Download each image the summary kept into `capture/<slug>_files/`, then point its link at
   `<slug>_files/<file>`. Drop query strings from file names. Check each download is a non-empty
   image, and flatten transparent ones onto white, or they vanish in Obsidian's dark theme. Hint:
   `ffprobe` shows alpha in `pix_fmt`; `ffmpeg` can overlay the image on a white `color` source.
5. Write `capture/<slug>.md`: the frontmatter below, then the summary as returned. Leave out any
   notes after the summary; pass on what's worth knowing to the user.
6. Tell the user the note's path and how many images were saved. Don't edit the summary unless
   asked.

## Note format

- Slug: lowercase-kebab, `<author>-<short-title>` when the author is known, such as
  `justin-sung-3-thinking-habits`.
- The summary's source line reads `Source: <author>, <outlet>, <url>`.

```markdown
---
type: topic
updated: <today, YYYY-MM-DD>
---
```
