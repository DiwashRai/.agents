# Web pages

## Usage

- defuddle parse "https://example.com/post" --markdown --frontmatter -o "<scratch>\page.md"
- defuddle parse "C:\path\page.html" --markdown --frontmatter -o "<scratch>\page.md"
- defuddle parse --help

## Notes

- Defuddle's metadata is often weak: the title can be the URL slug and the author empty. Take both
  from the article body when that happens.
- The output still holds site images such as logos and counters. The summarizer's image rule drops
  them.
- On a 403, retry with `-u` and a browser user agent.
- A page that needs JavaScript comes back near empty. Ask the user to save it as `.mhtml`.
- Defuddle can't read `.mhtml`. Give the file to the summarizer directly and say it's
  quoted-printable HTML: `=` at a line end is a soft break and `=3D` is `=`. Its images are
  embedded, so skip images for it.
