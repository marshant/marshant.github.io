# techaddiction.co.uk

Denise Marshall's website, rebuilt as a static [Eleventy](https://www.11ty.dev/) site from the Wayback Machine archive after the original WordPress server was lost in 2026.

All 46 blog posts (2009–2024), the Work, Education, Contact and Portfolio pages, the archived comments, and every surviving image and PDF have been recovered. Post addresses are unchanged (`/2019/10/adhd/` etc.), so existing links and search results keep working. See [MISSING.md](MISSING.md) for the few files the archive never captured.

## Working on the site

```bash
npm install
npm start          # live preview at http://localhost:8080
npm run build      # writes the finished site to public/
```

## Where things live

| Path | What it is |
|---|---|
| `src/posts/YYYY/MM-slug.md` | Blog posts. Front matter holds the title, date, permalink, categories and any archived comments. |
| `src/pages/*.md` | Home, Work, Education, Contact and Portfolio pages. The Work and Education pages keep WordPress's block HTML so their layouts survive. |
| `src/wp-content/uploads/` | Images and documents, at their original WordPress paths. |
| `src/_data/site.json` | Site title, tagline and menu. |
| `src/_data/terms.json` | Display names for categories and tags. |
| `src/_includes/layouts/` | Page templates. |
| `src/css/style.css` | Styling, modelled on the AnaLog theme the old site used. |
| `eleventy.config.js` | Build settings, including the list of old WordPress addresses (feeds, author pages, monthly archives) that get redirect pages. |
| `src/static/CNAME` | The custom domain for GitHub Pages. |
| `scripts/extract.py` | The one-off script that converted the archive to Markdown, kept for reference. |

## Writing a new post

Create `src/posts/2026/12-my-new-post.md`:

```markdown
---
title: My new post
date: 2026-12-01T19:00:00+00:00
permalink: /2026/12/my-new-post/
categories:
- technical-writing
---

Post text in Markdown.
```

Categories use the slugs in `src/_data/terms.json`; add a new entry there for a new category.
Tags work the same way with a `postTags:` list.

## Deploying (GitHub Pages)

1. Create a GitHub repository and push this folder to its `main` branch.
2. In the repository, go to **Settings → Pages** and set **Source** to **GitHub Actions**.
   The workflow in `.github/workflows/deploy.yml` then builds and publishes the site on every push.
3. Still in **Settings → Pages**, enter `www.techaddiction.co.uk` as the custom domain, and tick
   **Enforce HTTPS** once the certificate has been issued (usually within an hour).
4. At the domain registrar, set up DNS:
   - `www` → CNAME → `<github-username>.github.io`
   - the bare domain → A records `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`

   GitHub then redirects `techaddiction.co.uk` to `www.techaddiction.co.uk` automatically.

Optionally, verify the domain under your GitHub account's **Settings → Pages** first, which stops anyone else from claiming it on GitHub.

GitHub Pages can't do server-side redirects, so the old WordPress addresses (`/feed/`, author pages, monthly archives and so on) are generated as small forwarding pages. The RSS feed is at `/feed.xml`; feed readers pointed at the old `/feed/` address should find it from the forwarding page's feed link, but anyone who notices their reader has stopped updating may need to re-subscribe.
