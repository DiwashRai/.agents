# Audio sources

## Usage

- yt-dlp --js-runtimes node --no-simulate --print "%(title)s | %(channel)s | %(description).300s"
  --print "%(subtitles.en&hand-written en subtitles|auto-captions only)s" --write-auto-subs
  --sub-langs en-orig --sub-format vtt --skip-download -o "<scratch>\%(id)s.%(ext)s" <url>
- python -I <skill>\scripts\vtt_to_text.py "<scratch>\<id>.en-orig.vtt" "<scratch>\<id>.txt"

The first prints title, channel, description start and whether hand-written subtitles exist, and
saves the captions. The second gives one paragraph per ~30 s, each led by `[mm:ss]`.

## Notes

- `--js-runtimes node`: only `deno` is enabled by default, and formats go missing without a runtime.
- Files already in `<scratch>` are skipped without a message. Reuse them.
- No `.vtt` written: yt-dlp only warns. Run `--list-subs` to see the tracks.
- `en-orig` is the auto-caption track in the spoken language. `en` is a translation of it and tends
  to fail with HTTP 429.
- "hand-written en subtitles" printed: the first call has already saved the auto-captions. Fetch the
  hand-written ones in a second call and use `<id>.en.vtt` from then on:
  `yt-dlp --js-runtimes node --write-subs --sub-langs en --sub-format vtt --skip-download -o "<scratch>\%(id)s.%(ext)s" <url>`
- The channel is the outlet. The speaker is often only in the title or the description.
- Audio without captions (podcast feeds) is untested. Starting point: `yt-dlp -x`, then Whisper.
