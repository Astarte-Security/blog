# Astarte blog

Slides, talks and write-ups. Plain static files, no site generator. To be served from `blog.astarte.security`.

## Layout

| Path | What it is |
|---|---|
| `index.html` | The landing page: one card per post. |
| `icon.svg` | The favicon. |
| `is-rsa-broken/` | Slide deck: "Is RSA Broken? Should I Panic?" |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. |

Every post lives in its own folder with an `index.html`, so its address is `/<folder>/`.

## Add a post

1. Put the post in a new folder with an `index.html`.
2. In the landing page, copy one `<li>` card, put it first, and change the link, label, title and text.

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

In the deck: arrow keys move, `N` shows notes, `G` the glossary, `C` the contents, `F` goes full screen.

## License

Astarte Security's own slides and write-ups in this repository are licensed under [Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0). Material from other people that a post quotes or shows, such as tweets, screenshots and logos, belongs to its owners and is not covered.
