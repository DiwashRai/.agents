# Videos where the visuals matter

## Usage

1. Run the `audio.md` yt-dlp command, swapping `--skip-download` for
   `-f "bv*[height<=720]" --remux-video mp4`. 720p is enough to read slides. If it prints
   "hand-written en subtitles", fetch those in a second call, as `audio.md` says.
2. See the layout (Options below) on `<slug>_sheets\overview.png`, 36 frames spread over the video.
   Measure the slide area, if needed, on `frame.png` beside it, a full-size frame:
   `python -I <skill>\scripts\slide_frames.py "<scratch>\<id>.mp4" "<scratch>\<slug>_files" --overview`
3. Grab one frame per slide into `<slug>_files`, plus contact sheets into `<slug>_sheets`:
   `python -I <skill>\scripts\slide_frames.py "<scratch>\<id>.mp4" "<scratch>\<slug>_files" [options]`
   Each run clears the previous frames and sheets, but keeps the overview.
4. Check that every slide on the overview appears on the sheets. If one is missing, lower
   `--threshold` and repeat step 3.
5. Look at each `sheet-N.png` and delete the frames that don't add value (see below). Open a
   full-size frame only when its sheet cell is unclear.
6. Convert the captions with the kept frames placed where their slides appear. With hand-written
   subtitles, the file is `<id>.en.vtt`:
   `python -I <skill>\scripts\vtt_to_text.py "<scratch>\<id>.en-orig.vtt" "<scratch>\<id>.txt" --frames "<scratch>\<slug>_files"`
7. For step 4 of the skill, copy `<slug>_files` into `capture\` instead of downloading images.
   Delete any frames the summary dropped. Frames have no alpha, so skip flattening.

## Options

- `--detect-area w:h:x:y`: the box to look for slide changes in (frames are still saved whole), for
  a slide beside a speaker or inside sponsor bars. Pixels or fractions both work; one talk's was
  `"iw*0.59:ih*0.6:iw*0.38:ih*0.2"`. Whole-frame detection found 18 of its 49 changes. Full-screen
  slides don't need it.
- `--threshold` (default 0.05): lower it when a slide on the overview is missing from the sheets,
  raise it when the sheets are mostly noise. Dark same-layout slides scored 0.06 at a change. White
  slides beside a camera shot needed 0.02.
- `--min` (default 4 s) drops shorter segments as transitions. Lower it for fast talks.
- Speaker on camera only, or slides seen only between camera cuts: frames add little. Treat the
  video as audio, or pick a few frames by hand.

## What to keep

Keep a frame when the summary loses something without it:

- diagrams, architectures and flows
- charts, tables and figures with numbers
- code, configs, prompts and example output
- side-by-side comparisons

Drop:

- title, agenda, section-divider and closing slides
- the speaker, the audience and stage shots
- text-only slides, including labelled columns over decorative pictures, since the transcript says
  the same thing
- earlier states of a slide that builds up in steps, and repeats of a slide shown before
- demo screens that aren't readable at full size
- ads, sponsor slides, and video clips played inside the talk
