# Riichard.com

This is my personal website. See https://riichard.com/

The site is built with [Hugo](https://gohugo.io/) from the `hugo/` directory and
deployed to GitHub Pages by `.github/workflows/hugo.yml` on every push to `gh-pages`.

## Local preview

Requires Hugo extended (`brew install hugo`).

```sh
hugo server --source hugo -D
```

Then open http://localhost:1313/. The server live-reloads on changes to content,
layouts and assets. `-D` includes draft pages; drop it to preview only what will
be published.

## Production build

```sh
hugo --minify --source hugo
```

Output goes to `hugo/public/` (gitignored). This is the same command CI runs.

## Layout

- `hugo/content/` — pages (`projects/`, `photos/`, `about.md`)
- `hugo/layouts/` — templates and partials
- `hugo/assets/` — CSS processed by Hugo Pipes
- `hugo/static/` — files copied as-is
- `hugo/hugo.toml` — site config

The Jekyll files at the repo root (`_posts/`, `_layouts/`, `_config.yml`, etc.)
are from the previous version of the site and are not used by the Hugo build.
