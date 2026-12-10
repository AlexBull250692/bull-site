#!/usr/bin/env python3
"""Builds bull.film from site.json + projects.json.

    python3 build.py

Writes index.html, 404.html, sitemap.xml and project/<slug>/index.html.
Those generated files are what gets published, so commit them too.
No dependencies beyond Python 3.
"""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
PROJECTS = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["projects"]

e = html.escape

# "noindex": true in site.json keeps search engines away (used while this is only a preview)
ROBOTS = '<meta name="robots" content="noindex, nofollow">\n' if SITE.get("noindex") else ""

ICON_INSTAGRAM = '<svg fill="currentColor" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24.5 24.5" aria-hidden="true"><path d="M12.28,5.93c-3.5,0-6.29,2.84-6.29,6.29s2.79,6.29,6.29,6.29,6.29-2.79,6.29-6.29-2.84-6.29-6.29-6.29ZM12.28,16.32c-2.24,0-4.1-1.8-4.1-4.1s1.8-4.05,4.1-4.05,4.05,1.8,4.05,4.05-1.8,4.1-4.05,4.1ZM20.26,5.71c0,.82-.66,1.48-1.48,1.48s-1.48-.66-1.48-1.48.66-1.48,1.48-1.48,1.48.66,1.48,1.48ZM24.42,7.19c-.11-1.97-.55-3.72-1.97-5.14-1.42-1.42-3.17-1.86-5.14-1.97C15.29-.03,9.21-.03,7.19.08c-1.97.11-3.66.55-5.14,1.97C.63,3.47.19,5.22.08,7.19-.03,9.21-.03,15.29.08,17.31c.11,1.97.55,3.66,1.97,5.14,1.48,1.42,3.17,1.86,5.14,1.97,2.02.11,8.09.11,10.12,0,1.97-.11,3.72-.55,5.14-1.97,1.42-1.48,1.86-3.17,1.97-5.14.11-2.02.11-8.09,0-10.12ZM21.79,19.44c-.38,1.09-1.26,1.91-2.3,2.35-1.64.66-5.47.49-7.22.49s-5.63.16-7.22-.49c-1.09-.44-1.91-1.26-2.35-2.35-.66-1.59-.49-5.41-.49-7.22s-.16-5.58.49-7.22c.44-1.04,1.26-1.86,2.35-2.3,1.59-.66,5.41-.49,7.22-.49s5.58-.16,7.22.49c1.04.38,1.86,1.26,2.3,2.3.66,1.64.49,5.47.49,7.22s.16,5.63-.49,7.22Z"/></svg>'
ICON_LINKEDIN = '<svg fill="currentColor" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24.5 24.5" aria-hidden="true"><path d="M22.75,0H1.7C.77,0,0,.82,0,1.8v20.95c0,.98.77,1.75,1.7,1.75h21.05c.93,0,1.75-.77,1.75-1.75V1.8c0-.98-.82-1.8-1.75-1.8ZM7.38,21h-3.61v-11.65h3.61v11.65ZM5.58,7.71c-1.2,0-2.13-.93-2.13-2.08s.93-2.13,2.13-2.13,2.08.98,2.08,2.13-.93,2.08-2.08,2.08ZM21,21h-3.66v-5.69c0-1.31,0-3.06-1.86-3.06s-2.19,1.48-2.19,3.01v5.74h-3.61v-11.65h3.45v1.59h.05c.49-.93,1.7-1.91,3.45-1.91,3.66,0,4.38,2.46,4.38,5.58v6.4Z"/></svg>'
ICON_YOUTUBE = '<svg fill="currentColor" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 29.91 21" aria-hidden="true"><path d="M29.26,3.34c-.33-1.31-1.37-2.35-2.62-2.68-2.35-.66-11.65-.66-11.65-.66,0,0-9.35,0-11.7.66C2.02.98.98,2.02.66,3.34c-.66,2.3-.66,7.22-.66,7.22,0,0,0,4.87.66,7.22.33,1.31,1.37,2.3,2.62,2.62,2.35.6,11.7.6,11.7.6,0,0,9.3,0,11.65-.6,1.26-.33,2.3-1.31,2.62-2.62.66-2.35.66-7.22.66-7.22,0,0,0-4.92-.66-7.22ZM11.92,14.98V6.12l7.77,4.43-7.77,4.43Z"/></svg>'
ICON_PLUS = '<svg width="100%" viewBox="0 0 27 27" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M13 26.8701L13 -8.34465e-07" stroke="currentColor" stroke-width="3"/><path d="M0 13.435L26.8701 13.435" stroke="currentColor" stroke-width="3"/></svg>'
ICON_MENU_ARROW = '<svg width="100%" viewBox="0 0 23 23" fill="currentColor" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M0.499999 21C0.499999 21.8284 1.17157 22.5 2 22.5L15.5 22.5C16.3284 22.5 17 21.8284 17 21C17 20.1716 16.3284 19.5 15.5 19.5L3.5 19.5L3.5 7.5C3.5 6.67157 2.82843 6 2 6C1.17157 6 0.500001 6.67157 0.500001 7.5L0.499999 21ZM19.9393 0.93934L0.93934 19.9393L3.06066 22.0607L22.0607 3.06066L19.9393 0.93934Z"/></svg>'
ICON_BACK_ARROW = '<svg width="100%" viewBox="0 0 29 23" fill="currentColor" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M0.939402 10.4393C0.353615 11.0251 0.353615 11.9749 0.939402 12.5607L10.4853 22.1066C11.0711 22.6924 12.0209 22.6924 12.6067 22.1066C13.1924 21.5208 13.1924 20.5711 12.6067 19.9853L4.12138 11.5L12.6067 3.01472C13.1925 2.42893 13.1925 1.47918 12.6067 0.893397C12.0209 0.30761 11.0711 0.30761 10.4853 0.893397L0.939402 10.4393ZM28.8701 10L2.00006 10L2.00006 13L28.8701 13L28.8701 10Z"/></svg>'


PERSON = json.dumps({
    "@context": "https://schema.org", "@type": "Person", "name": "Alex Bull",
    "jobTitle": "Filmmaker and Motion Designer", "url": SITE["url"] + "/",
    "email": "mailto:" + SITE["email"], "sameAs": list(SITE["socials"].values()),
    "address": {"@type": "PostalAddress", "addressRegion": "South Wales", "addressCountry": "GB"},
}, ensure_ascii=False)
# Homepage only: connect to Vimeo early (the showreel starts sooner) + who-this-is data for search engines
HOME_EXTRA = ('<link rel="preconnect" href="https://player.vimeo.com">\n'
              '<link rel="preconnect" href="https://i.vimeocdn.com" crossorigin>\n'
              '<link rel="preconnect" href="https://f.vimeocdn.com" crossorigin>\n'
              f'<script type="application/ld+json">{PERSON}</script>\n')


def rich(line):
    """Tiny markup for credit lines: **bold** and [text](url)."""
    out = e(line, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)",
                 r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', out)
    return out


def head(title, description, base, canonical, image="assets/og-image.jpg", extra=""):
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(description)}">
{ROBOTS}<link rel="canonical" href="{e(canonical)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:site_name" content="Alex Bull">
<meta property="og:image" content="{e(SITE['url'])}/{e(image)}">
<meta name="twitter:card" content="summary_large_image">
{extra}<link rel="preload" href="{base}assets/fonts/ApfelGrotezk-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/css/site.css?v=3">
<link rel="icon" type="image/png" href="{base}assets/img/favicon.png">
<link rel="apple-touch-icon" href="{base}assets/img/apple-touch-icon.png">
</head>
<body>
"""


def nav_and_menu(base, home_href, is_home):
    s = SITE["socials"]
    current = ' aria-current="page"' if is_home else ""
    paragraphs = "".join(f"<p>{e(p, quote=False)}</p>" for p in SITE["menu_paragraphs"])
    return f"""<div class="nav-bar">
  <a href="{home_href}"{current} class="logo w-inline-block" aria-label="Alex Bull — home"><img src="{base}assets/img/logo.png" alt=""></a>
  <div class="nav-socials">
    <a aria-label="Link to Instagram" rel="noopener noreferrer" href="{e(s['instagram'])}" target="_blank" class="social-link w-inline-block"><div class="social-img w-embed">{ICON_INSTAGRAM}</div></a>
    <a aria-label="Link to LinkedIn" rel="noopener noreferrer" href="{e(s['linkedin'])}" target="_blank" class="social-link is-linked w-inline-block"><div class="social-img w-embed">{ICON_LINKEDIN}</div></a>
    <a aria-label="Link to YouTube" rel="noopener noreferrer" href="{e(s['youtube'])}" target="_blank" class="social-link is-yt w-inline-block"><div class="social-img w-embed">{ICON_YOUTUBE}</div></a>
  </div>
  <button type="button" class="nav-button" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><div class="menu-open w-embed">{ICON_PLUS}</div></button>
</div>
<div class="menu" id="menu">
  <div class="menu-background"></div>
  <div class="menu-content">
    <div class="menu-column-1">
      <div class="menu-header"><div class="heading w-richtext"><p>{e(SITE['menu_heading'], quote=False)}</p></div></div>
      <div class="menu-intro"><div class="text-rich-text w-richtext">{paragraphs}</div></div>
      <a href="mailto:{e(SITE['email'])}" class="text-cta">Say hello ✉️</a>
    </div>
    <div class="menu-column-2">
      <div><div><a href="mailto:{e(SITE['email'])}" class="decoration-none">{e(SITE['email'])}</a><br><a href="tel:{e(SITE['phone_link'])}" class="decoration-none">{e(SITE['phone_display'])}</a></div></div>
      <div class="menu-arrow w-embed">{ICON_MENU_ARROW}</div>
      <div><span class="text-color-grey">Notable clients:</span> {e(SITE['notable_clients'], quote=False)}<br><br><span class="text-color-grey">Notable Studios: </span>{e(SITE['notable_studios'], quote=False)}</div>
    </div>
  </div>
  <div class="copyright">{e(SITE['copyright'], quote=False)}</div>
</div>
"""


def footer(base):
    s = SITE["socials"]
    chunk = '<div class="marquee-text"><div>Get in touch</div><div>↓</div><div>Get in touch</div><div>↓</div></div>'
    return f"""<div class="footer-component">
  <div class="marquee-wrapper">
    <div class="marquee-track">{chunk * 8}</div>
  </div>
  <div class="footer">
    <a href="#" class="logo w-inline-block" aria-label="Back to top"><img src="{base}assets/img/logo.png" loading="lazy" alt=""></a>
    <div class="footer-contact"><a href="mailto:{e(SITE['email'])}" class="decoration-none">{e(SITE['email'])}</a><br><a href="tel:{e(SITE['phone_link'])}" class="decoration-none">{e(SITE['phone_display'])}</a></div>
    <div class="footer-socials">
      <a href="{e(s['instagram'])}" target="_blank" rel="noopener noreferrer" class="footer-link w-inline-block"><div>Instagram</div></a>
      <a href="{e(s['linkedin'])}" target="_blank" rel="noopener noreferrer" class="footer-link w-inline-block"><div>LinkedIn</div></a>
      <a href="{e(s['youtube'])}" target="_blank" rel="noopener noreferrer" class="footer-link w-inline-block"><div>YouTube</div></a>
    </div>
    <div class="footer-copyright">{e(SITE['copyright'], quote=False)}</div>
  </div>
</div>
<script src="{base}assets/js/site.js?v=3" defer></script>
</body>
</html>
"""


def card(p):
    return f"""        <div role="listitem" class="portfolio-item">
          <a href="project/{e(p['slug'])}/" class="project-card w-inline-block" data-preview="{e(p.get('hover_vimeo') or '')}" data-title="{e(p['title'])}">
            <div class="project-title">{e(p['title'], quote=False)}</div>
            <img alt="" loading="lazy" src="assets/img/projects/{e(p['thumb'])}" class="image-cover">
            <div class="video-container"><div class="video-embed w-embed"></div></div>
          </a>
        </div>
"""


def home():
    reel = SITE["showreel_vimeo"]
    cards = "".join(card(p) for p in PROJECTS)
    return (
        head(SITE["title"], SITE["description"], "", SITE["url"] + "/", extra=HOME_EXTRA)
        + nav_and_menu("", "./", True)
        + f"""<h1 class="visually-hidden">Alex Bull — Filmmaker and Motion Designer, South Wales</h1>
<section id="hero" class="hero-section">
  <div class="video-overlay"></div>
  <div class="hero-video"><div class="video-embed w-embed"><iframe src="https://player.vimeo.com/video/{reel}?background=1" title="Showreel Video" allow="autoplay; fullscreen" tabindex="-1"></iframe></div></div>
</section>
<section class="section background-color-grey">
  <a href="https://vimeo.com/{reel}" class="showreel-link w-inline-block" data-vimeo="{reel}"><div>Watch Showreel ↗</div></a>
  <div class="padding-section-large">
    <div class="page-padding text-color-black">
      <div class="certs"><img src="assets/img/dandad-cert-1.png" loading="lazy" alt="D&amp;AD award" class="cert-image"><img src="assets/img/dandad-cert-2.png" loading="lazy" alt="D&amp;AD award" class="cert-image"></div>
      <div class="margin-bottom margin-huge"><div class="heading w-richtext"><p class="paragraph">{e(SITE['home_intro'], quote=False)} <a href="mailto:{e(SITE['email'])}">Say hello ✉️</a></p></div></div>
      <div role="list" class="portfolio-list">
{cards}      </div>
    </div>
  </div>
  <div class="home-bg"></div>
</section>
<div class="lightbox" role="dialog" aria-modal="true" aria-label="Showreel">
  <button type="button" class="lightbox-close" aria-label="Close showreel">×</button>
  <div class="lightbox-frame"></div>
</div>
"""
        + footer("")
    )


def video_hints(video):
    """Connect to the video host straight away so the project film starts loading sooner."""
    if not video:
        return ""
    hosts = (["https://www.youtube.com", "https://i.ytimg.com"] if video["type"] == "youtube"
             else ["https://player.vimeo.com", "https://i.vimeocdn.com", "https://f.vimeocdn.com"])
    return "".join(f'<link rel="preconnect" href="{h}">\n' for h in hosts)


def embed(video):
    if not video:
        return ""
    if video["type"] == "youtube":
        src = f"https://www.youtube.com/embed/{video['id']}"
        if video.get("start"):
            src += f"?start={int(video['start'])}"
        label = "YouTube embed"
    else:
        src = f"https://player.vimeo.com/video/{video['id']}"
        label = "Vimeo embed"
    return (f'<div style="padding-top:{video.get("ratio", 56.25)}%" class="w-video w-embed">'
            f'<iframe src="{src}" title="{label}" '
            f'allow="autoplay; fullscreen; encrypted-media; picture-in-picture" allowfullscreen></iframe></div>')


def project(p):
    base = "../../"
    credits = "".join(f"<p>{rich(line) if line else '&zwj;'}</p>" for line in p.get("credits", []))
    return (
        head(f"{p['title']} — Alex Bull", p["intro"], base, f"{SITE['url']}/project/{p['slug']}/",
             image=f"assets/img/projects/{p['thumb']}", extra=video_hints(p.get('video')))
        + nav_and_menu(base, base, False)
        + f"""<section class="section">
  <div class="padding-section-large">
    <div class="page-padding">
      <div class="margin-top margin-large">
        <div class="margin-bottom margin-huge">
          <div class="margin-bottom margin-small"><h1 class="intro-text" style="font-weight:400;margin:0">{e(p['intro'], quote=False)}</h1></div>
          <div class="text-color-grey">{e(p['role'], quote=False)}</div>
        </div>
      </div>
      <div class="margin-bottom margin-huge">{embed(p.get('video'))}</div>
      <div class="credits w-richtext">{credits}</div>
      <a href="{base}" class="return-link w-inline-block"><div class="arrow-icon w-embed">{ICON_BACK_ARROW}</div><div>Back to Portfolio</div></a>
    </div>
  </div>
  <div class="grey-bg is65"></div>
</section>
"""
        + footer(base)
    )


def not_found():
    return (
        head("Page not found — Alex Bull", "Page not found.", "/", SITE["url"] + "/")
        + nav_and_menu("/", "/", False)
        + """<section class="section">
  <div class="padding-section-large"><div class="page-padding"><div class="margin-top margin-large">
    <div class="margin-bottom margin-small"><h1 class="intro-text" style="font-weight:400;margin:0">That page doesn’t exist.</h1></div>
    <a href="/" class="return-link w-inline-block" style="bottom:0"><div>Back to Portfolio</div></a>
  </div></div></div>
</section>
"""
        + footer("/")
    )


def main():
    slugs = [p["slug"] for p in PROJECTS]
    assert len(slugs) == len(set(slugs)), "Two projects share the same slug"

    (ROOT / "index.html").write_text(home(), encoding="utf-8")
    (ROOT / "404.html").write_text(not_found(), encoding="utf-8")

    out = ROOT / "project"
    out.mkdir(exist_ok=True)
    for stale in out.iterdir():  # a removed project shouldn't leave its old page behind
        if stale.is_dir() and stale.name not in slugs:
            shutil.rmtree(stale)
    for p in PROJECTS:
        d = out / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(project(p), encoding="utf-8")

    urls = [SITE["url"] + "/"] + [f"{SITE['url']}/project/{s}/" for s in slugs]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")

    (ROOT / "robots.txt").write_text(
        ("User-agent: *\nDisallow: /\n" if SITE.get("noindex")
         else f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url']}/sitemap.xml\n"), encoding="utf-8")

    missing = [p["thumb"] for p in PROJECTS if not (ROOT / "assets/img/projects" / p["thumb"]).exists()]
    print(f"Built homepage + {len(PROJECTS)} project pages.")
    if missing:
        print("Missing thumbnails in assets/img/projects/:", ", ".join(missing))


if __name__ == "__main__":
    main()
