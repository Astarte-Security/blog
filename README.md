# Astarte blog

Slides, talks and write-ups. Plain static files, no site generator. To be served from `blog.astarte.security`.

## Layout

| Path | What it is |
|---|---|
| `index.html` | The landing page: one card per post. |
| `icon.svg` | The favicon. |
| `is-rsa-broken/` | Slide deck: "Is RSA Broken? Should I Panic?" |
| `why-aspnet-will-annihilate-humanity/` | Slide deck: "Why ASP.NET will annihilate humanity" (NemesIIS, CVE-2026-142748) |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

Every post lives in its own folder with an `index.html`, so its address is `/<folder>/`.

## Add a post

1. Put the post in a new folder with an `index.html`.
2. In the landing page, copy one `<li>` block and put it first. The block holds the card and the short summary that opens when the card is clicked. Change the link (it appears twice), the label, the title, the text and the three summary points.
3. Give the summary its own `id`, and put the same value in `data-summary` on the card.

A click on a card opens the summary, and its "Start the slides" button opens the post. With JavaScript off, the card links straight to the post.

Links on the landing page are relative, so the site works at any address.

## Preview

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000/`.

## The RSA deck

`is-rsa-broken/index.html` is one built file. Do not edit it by hand. Edit the parts in `is-rsa-broken/src/`, then rebuild:

```bash
sh is-rsa-broken/build.sh
```

The build needs Python 3 and nothing else.

- `src/` holds the slides, in order. `85-sources.html` is generated from the links on the slides.
- `data/tweets.json` holds the post data for the tweet cards (names, text, counts as of 7 December 2026).
- `assets/` holds the images and profile pictures. The build puts them inside `index.html`.
- `tools/expand.py` builds the tweet cards. It stops the build if a quoted post is not word for word.

In the deck: arrow keys move between slides, `N` shows notes, `G` the glossary, `C` the contents, `F` goes full screen.

Each slide builds itself: its parts appear one after another, then the slide waits for an arrow key. Going back shows a slide complete at once. The timing is the `PACE` block near the top of the script in `src/95-tail.html`:

| Setting | Default | Meaning |
|---|---|---|
| `step` | 600 ms | Gap between two parts. |
| `first` | 450 ms | Pause after the slide's opening animation, before the first part. |
| `beat` | 150 ms | Extra pause after a part that draws a line or grows a bar. |
| `punch` | 350 ms | Extra pause before the closing line of a slide. |

With the browser's "reduce motion" setting on, every part is shown at once.

## The NemesIIS deck

`why-aspnet-will-annihilate-humanity/index.html` is one self-contained file. Its fonts and images are inside it, and it loads nothing from other sites.

In the deck: arrow keys move between slides, `D` shows more detail, `N` shows notes, `T` changes the theme, `I` plays the intro, `F` goes full screen. The address ends in `#` and the slide number, so a link can open a given slide.

## License

Astarte Security's own slides and write-ups in this repository are licensed under [Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0). Material from other people that a post quotes or shows, such as tweets, screenshots and logos, belongs to its owners and is not covered.
