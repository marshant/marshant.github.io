#!/usr/bin/env python3
"""Convert the Wayback Machine download of techaddiction.co.uk into
Eleventy-ready Markdown files.

Usage: python3 -I extract.py <downloaded site dir> <eleventy project dir>
"""
import json
import os
import re
import shutil
import sys
from datetime import datetime
from urllib.parse import unquote, urlparse

import yaml
from bs4 import BeautifulSoup, Comment, NavigableString
from markdownify import MarkdownConverter

SRC, OUT = (os.path.abspath(p) for p in sys.argv[1:3])
CONTENT = os.path.join(OUT, "src")
HOST_RE = re.compile(r"^(?:https?:)?//(?:www\.)?techaddiction\.co\.uk", re.I)

# Pages to keep, mapped from archive path to the new permalink.
PAGES = {
    "index.html": "/",
    "portfolio/index.html": "/portfolio/",
    "portfolio/curriculum-vitae/index.html": "/portfolio/curriculum-vitae/",
    "portfolio/documentation/index.html": "/portfolio/documentation/",
    "portfolio/presentations/index.html": "/portfolio/presentations/",
    "portfolio/publicity/index.html": "/portfolio/publicity/",
    "education/index.html": "/education/",
    "contact/index.html": "/contact/",
}

report = {"missing_assets": {}, "posts": [], "pages": [], "html_bodies": []}
used_assets = set()
term_names = {"category": {}, "tag": {}}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return BeautifulSoup(f, "lxml")


def local_path(url):
    """Return the site-relative path for a URL on the old domain, else None."""
    if not url:
        return None
    url = url.strip()
    if HOST_RE.match(url):
        path = HOST_RE.sub("", url) or "/"
    elif url.startswith("/") and not url.startswith("//"):
        path = url
    else:
        return None
    return path


def asset_candidates(path):
    """Archive copies to try for an upload: as given, then the full-size original."""
    p = unquote(urlparse(path).path).lstrip("/")
    yield p
    full = re.sub(r"-\d+x\d+(\.\w+)$", r"\1", p)
    if full != p:
        yield full
    stem, ext = os.path.splitext(full)
    yield stem + ext.lower()
    yield stem + ext.upper()


def find_asset(path):
    for cand in asset_candidates(path):
        if os.path.isfile(os.path.join(SRC, cand)):
            used_assets.add(cand)
            return "/" + cand
    return None


def note_missing(path, where):
    p = unquote(urlparse(path).path)
    report["missing_assets"].setdefault(p, set()).add(where)


def clean_body(node, where):
    """Tidy a content node in place and return it."""
    for el in node.find_all(["script", "style", "noscript", "form"]):
        el.decompose()
    for c in node.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for sel in [".sharedaddy", ".jp-relatedposts", ".wp-block-search", ".screen-reader-text",
                ".post-edit-link", "#jp-post-flair"]:
        for el in node.select(sel):
            el.decompose()
    # WordPress emoji images back to plain text
    for img in node.select("img.emoji, img.wp-smiley"):
        img.replace_with(img.get("alt", ""))

    # Images
    for img in node.find_all("img"):
        src = local_path(img.get("src")) or img.get("src", "")
        for a in ("srcset", "sizes", "loading", "decoding", "data-attachment-id",
                  "data-permalink", "data-orig-file", "data-orig-size", "data-comments-opened",
                  "data-image-meta", "data-image-title", "data-image-description",
                  "data-medium-file", "data-large-file", "fetchpriority"):
            img.attrs.pop(a, None)
        if "wp-content/uploads" in src:
            found = find_asset(src)
            if not found:
                # try any srcset-like full-size via parent link
                parent = img.find_parent("a")
                alt_src = local_path(parent.get("href")) if parent else None
                found = find_asset(alt_src) if alt_src and "wp-content/uploads" in alt_src else None
            if found:
                img["src"] = found
                img["loading"] = "lazy"
            else:
                note_missing(src, where)
                if not (img.get("alt") or "").strip():
                    img.decompose()
                    continue
                ph = BeautifulSoup("", "lxml").new_tag("span", attrs={"class": "missing-image"})
                ph.string = "[Image not archived" + (f": {img.get('alt')}" if img.get("alt") else "") + "]"
                img.replace_with(ph)
        elif src.startswith("http://") and "gravatar" not in src:
            img["src"] = src  # external image, leave as-is
    # Links
    for a in node.find_all("a"):
        href = a.get("href")
        if href and re.match(r"^www\.[\w.-]+", href):  # bare domains in the original posts
            a["href"] = "https://" + href
            continue
        lp = local_path(href)
        if lp is None:
            continue
        if "wp-content/uploads" in lp:
            found = find_asset(lp)
            if found:
                a["href"] = found
            else:
                note_missing(lp, where)
                if a.find("img") or a.find(class_="missing-image"):
                    a.unwrap()
                else:
                    a.attrs = {"class": "missing-file", "title": "File not archived"}
        else:
            a["href"] = re.sub(r"/feed/?$", "/feed.xml", lp)
        a.attrs.pop("rel", None) if a.get("rel") == ["lightbox"] else None
    # The Tech Meetup talk was removed from Vimeo (see the July 2023 post); keep the text link only
    for el in node.select('iframe[src*="vimeo.com/video/73035069"]'):
        el.decompose()
    # Embedded objects / media pointing at the old host
    for el in node.find_all(["object", "iframe", "source", "video", "audio", "embed"]):
        for attr in ("data", "src", "poster"):
            lp = local_path(el.get(attr))
            if lp and "wp-content/uploads" in lp:
                found = find_asset(lp)
                if found:
                    el[attr] = found
                else:
                    note_missing(lp, where)
                    el.decompose()
                    break
    # Media & text blocks whose image was lost: let the text take the full width
    for fig in node.select("figure.wp-block-media-text__media"):
        if not fig.find(["img", "span", "video"]):
            block = fig.find_parent(class_="wp-block-media-text")
            fig.decompose()
            if block:
                block.attrs.pop("style", None)
                block["class"] = block.get("class", []) + ["no-media"]
    for fig in node.find_all("figure"):
        if not fig.find(["img", "span", "video", "iframe", "object", "table", "blockquote"]) and not fig.get_text(strip=True):
            fig.decompose()
    # Remove empty paragraphs
    for p in node.find_all("p"):
        if not p.get_text(strip=True) and not p.find(["img", "iframe", "span"]):
            p.decompose()
    return node


class MD(MarkdownConverter):
    def convert_span(self, el, text, **kw):
        if "missing-image" in (el.get("class") or []):
            return f"*{text}*"
        return text


def to_markdown(node):
    html = node.decode_contents()
    html = re.sub(r"</(em|strong|i|b)>(\s*)<\1>", r"\2", html)
    md = MD(heading_style="ATX", bullets="-", escape_asterisks=False, newline_style="backslash",
            escape_underscores=False, strip=["div", "figure"]).convert(html)
    md = re.sub(r"\n{3,}", "\n\n", md).strip()
    return md


NEEDS_HTML = ("wp-block-columns", "wp-block-gallery", "wp-block-media-text", "wp-block-table",
              "wp-block-embed", "wp-block-file", "wp-block-buttons", "wp-caption", "gallery")


def body_text(node, prefer_markdown=True):
    """Markdown where it converts cleanly, otherwise tidied HTML."""
    raw = str(node)
    if prefer_markdown and not node.find(["iframe", "table", "video", "audio"]) and \
            not any(k in raw for k in NEEDS_HTML):
        return to_markdown(node), "markdown"
    html = node.decode_contents()
    html = re.sub(r"\n\s*\n+", "\n", html).strip()
    return html, "html"


def front_matter(data):
    return "---\n" + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000) + "---\n\n"


def collect_terms(soup):
    for a in soup.select('a[href*="/category/"], a[href*="/tag/"]'):
        m = re.search(r"/(category|tag)/([^/]+)/?$", a.get("href", ""))
        name = a.get_text(strip=True)
        if m and name and not name.isdigit():
            term_names[m.group(1)].setdefault(m.group(2), name)


# --------------------------------------------------------------------------
# Posts
# --------------------------------------------------------------------------
def parse_comments(soup, where):
    out = []
    for li in soup.select("ol.comment-list li.comment, ol.commentlist li.comment"):
        author = li.select_one(".comment-author .fn, cite.fn, .fn")
        when = li.select_one(".comment-metadata time, time")
        body = li.select_one(".comment-content") or li.select_one(".comment-body")
        if not body:
            continue
        body = clean_body(BeautifulSoup(str(body), "lxml").body.contents[0], where)
        for el in body.select(".comment-author, .comment-meta, .reply, .comment-metadata"):
            el.decompose()
        depth = 1
        for c in li.get("class", []):
            if c.startswith("depth-"):
                depth = int(c.split("-")[1])
        out.append({
            "author": author.get_text(strip=True) if author else "Anonymous",
            "date": when.get("datetime") if when and when.get("datetime") else
                    (when.get_text(strip=True) if when else ""),
            "depth": depth,
            "content": body.decode_contents().strip(),
        })
    return out


def linquist_date(text):
    text = text.strip().split("|")[0].strip()
    for fmt in ("%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%dT12:00:00+00:00")
        except ValueError:
            pass
    return None


def convert_post(rel):
    soup = load(os.path.join(SRC, rel))
    collect_terms(soup)
    url = "/" + os.path.dirname(rel) + "/"
    m = re.match(r"/(\d{4})/(\d{2})/([^/]+)/", url)
    year, month, slug = m.groups()

    art = soup.select_one("article.type-post")
    if art:  # AnaLog / modern themes
        t = art.select_one(".entry-title")
        title = t.get_text(" ", strip=True) if t else ""
        if not title:  # untitled in WordPress: borrow the first sentence
            first = art.select_one(".entry-content").get_text(" ", strip=True)
            title = re.split(r"(?<=[.!?])\s", first, maxsplit=1)[0].rstrip(".")
            report.setdefault("untitled", []).append(url)
        pub = art.select_one("time.entry-date.published, time.published, time.entry-date")
        upd = art.select_one("time.updated")
        date = pub["datetime"] if pub else f"{year}-{month}-01T12:00:00+00:00"
        updated = upd["datetime"] if upd else None
        classes = art.get("class", [])
        cats = [c[9:] for c in classes if c.startswith("category-")]
        tags = [c[4:] for c in classes if c.startswith("tag-")]
        content = art.select_one(".entry-content")
    else:  # 2009 Linquist theme
        post = soup.select_one("#content .post")
        h = post.select_one(".right h2")
        title = h.get_text(" ", strip=True)
        meta = post.select_one(".meta")
        date = (linquist_date(meta.get_text()) if meta else None) or f"{year}-{month}-01T12:00:00+00:00"
        updated = None
        cats, tags = ["uncategorized"], []
        h.decompose()
        meta and meta.decompose()
        content = soup.new_tag("div")
        for part in post.select(".left, .right"):
            for child in list(part.contents):
                content.append(child)

    where = url
    content = clean_body(content, where)
    body, fmt = body_text(content)
    comments = parse_comments(soup, where)

    fm = {"title": title, "date": date}
    if url in report.get("untitled", []):
        fm["titleAddedOnRebuild"] = True
    if updated and updated[:10] != date[:10]:
        fm["updated"] = updated
    fm["permalink"] = url
    fm["categories"] = cats or ["uncategorized"]
    if tags:
        fm["postTags"] = tags
    if comments:
        fm["archivedComments"] = comments

    dest = os.path.join(CONTENT, "posts", year, f"{month}-{slug}.md")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(front_matter(fm) + body + "\n")
    report["posts"].append({"url": url, "title": title, "format": fmt, "comments": len(comments)})
    if fmt == "html":
        report["html_bodies"].append(url)


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
def convert_page(rel, permalink):
    soup = load(os.path.join(SRC, rel))
    collect_terms(soup)
    title_el = soup.select_one(".entry-title")
    title = title_el.get_text(" ", strip=True) if title_el else "Untitled"
    content = clean_body(soup.select_one(".entry-content"), permalink)
    body, fmt = body_text(content)
    fm = {"title": title, "permalink": permalink, "layout": "layouts/page.njk"}
    if permalink == "/":
        fm["layout"] = "layouts/home.njk"
    name = "index" if permalink == "/" else permalink.strip("/").replace("/", "-")
    dest = os.path.join(CONTENT, "pages", f"{name}.md")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(front_matter(fm) + body + "\n")
    report["pages"].append({"url": permalink, "title": title, "format": fmt})


# --------------------------------------------------------------------------
def main():
    posts = []
    for dp, dirs, files in os.walk(SRC):
        rel = os.path.relpath(os.path.join(dp, "index.html"), SRC)
        if "index.html" in files and re.match(r"^\d{4}/\d{2}/[^/]+/index\.html$", rel):
            posts.append(rel)
    for rel in sorted(posts):
        convert_post(rel)
    for rel, link in PAGES.items():
        convert_page(rel, link)
    # Pick up term names from listing pages too
    for dp, _, files in os.walk(SRC):
        if "index.html" in files and ("/category/" in dp or "/tag/" in dp):
            collect_terms(load(os.path.join(dp, "index.html")))

    # Copy every upload that is still referenced, plus the favicon set
    uploads_out = os.path.join(CONTENT, "wp-content", "uploads")
    for dp, _, files in os.walk(os.path.join(SRC, "wp-content", "uploads")):
        for f in files:
            rel = os.path.relpath(os.path.join(dp, f), SRC)
            if rel in used_assets or "justballoon" in f:
                dst = os.path.join(CONTENT, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(os.path.join(SRC, rel), dst)

    with open(os.path.join(CONTENT, "posts", "posts.11tydata.json"), "w") as f:
        f.write('{\n  "layout": "layouts/post.njk"\n}\n')

    data_dir = os.path.join(CONTENT, "_data")
    os.makedirs(data_dir, exist_ok=True)
    with open(os.path.join(data_dir, "terms.json"), "w", encoding="utf-8") as f:
        json.dump(term_names, f, indent=2, ensure_ascii=False, sort_keys=True)

    report["missing_assets"] = {k: sorted(v) for k, v in sorted(report["missing_assets"].items())}
    with open(os.path.join(OUT, "extract-report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"posts {len(report['posts'])} (html bodies {len(report['html_bodies'])}), "
          f"pages {len(report['pages'])}, assets copied {len(used_assets)}, "
          f"missing {len(report['missing_assets'])}")


main()
