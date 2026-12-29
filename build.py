"""Build powerliftingcoachacademy.com.

src/index.html holds the whole site in one file, one <div data-page> per page.
This script writes one HTML file per page to the repository root, so every page
has its own URL, title and description for search engines. GitHub Pages serves
/programs from programs.html.

Run python3 build.py after editing src/index.html, then commit both.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://powerliftingcoachacademy.com"
APPLY = "https://form.jotform.com/263495876047068"
NAME = "Powerlifting Coach Academy"

PAGES = {
    "home": ("Powerlifting Coach Academy | Mentorship and certification for coaches",
             "Mentorship, education and certification for powerlifting coaches who want to coach full time. Compare the Accelerator and Mastermind, and see the curriculum."),
    "programs": ("Accelerator and Mastermind for powerlifting coaches | " + NAME,
                 "Two 6-month mentorship programs for powerlifting coaches: Accelerator, to grow to 50+ athletes, and Mastermind, to lead a team and a roster of 51 to 100."),
    "curriculum": ("Powerlifting coach curriculum, week by week | " + NAME,
                   "Six months of paired lessons for powerlifting coaches: one track on coaching, one on business and systems. See what you learn and finish each month."),
    "certification": ("Powerlifting coach certification | " + NAME,
                      "A powerlifting coach certification graded on real programs, a real meet day and athlete care. See what Level 1 and Level 2 require."),
    "about": ("About the Powerlifting Coach Academy and Andres Allen",
              "Led by Andres Allen, the Academy exists to build full-time, professional powerlifting coaches with higher standards and more care for their athletes."),
    "guides": ("Guides for powerlifting coaches | " + NAME,
               "Practical guides for powerlifting coaches: how to become a coach, which certification to choose and how to get coaching clients."),
    "how-to-become-a-powerlifting-coach": ("How to become a powerlifting coach | " + NAME,
                                           "The skills, experience and first steps to become a powerlifting coach: learn the sport, coach a few lifters closely, build proof and set up a real service."),
    "powerlifting-coach-certifications-compared": ("Powerlifting coach certifications compared | " + NAME,
                                                   "USA Powerlifting, USPA and PCA coach certifications side by side: format, listed cost, requirements and who each one suits."),
    "how-to-get-powerlifting-clients": ("How to get powerlifting coaching clients | " + NAME,
                                        "A simple order of work for getting powerlifting coaching clients, from your first five athletes to a full roster."),
}
ARTICLES = [p for p in PAGES if p.startswith(("how-", "powerlifting-"))]

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "url": SITE + "/", "logo": SITE + "/logo.webp",
       "founder": {"@id": SITE + "/#andres"}}
PERSON = {"@type": "Person", "@id": SITE + "/#andres", "name": "Andres Allen", "alternateName": "Andrés Allen",
          "jobTitle": "Powerlifting coach", "url": SITE + "/about",
          "sameAs": ["https://www.disruptivestrength.com/about", "https://www.instagram.com/disruptivestrength/"]}


def path(page):
    return "/" if page == "home" else "/" + page


def schema(page, title, desc):
    url = SITE + path(page)
    if page == "home":
        graph = [ORG, PERSON, {"@type": "WebSite", "name": NAME, "url": SITE + "/", "publisher": {"@id": ORG["@id"]}}]
    elif page == "about":
        graph = [{"@type": "ProfilePage", "url": url, "mainEntity": PERSON}, ORG]
    elif page in ARTICLES:
        graph = [{"@type": "Article", "headline": title.split(" | ")[0], "description": desc, "url": url,
                  "mainEntityOfPage": url, "image": SITE + "/og.jpg", "author": PERSON, "publisher": ORG},
                 {"@type": "BreadcrumbList", "itemListElement": [
                     {"@type": "ListItem", "position": 1, "name": "Guides", "item": SITE + "/guides"},
                     {"@type": "ListItem", "position": 2, "name": title.split(" | ")[0], "item": url}]}]
    else:
        return ""
    return '<script type="application/ld+json">%s</script>\n' % json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def main():
    src = (ROOT / "src/index.html").read_text(encoding="utf-8")
    a, b = src.index("<main>") + 6, src.index("</main>")
    top, body, end = src[:a], src[a:b], src[b:]
    starts = [m.start() for m in re.finditer(r'<div data-page="', body)]
    blocks = [body[s:e] for s, e in zip(starts, starts[1:] + [len(body)])]
    names = [re.match(r'<div data-page="([^"]+)"', x).group(1) for x in blocks]
    assert sorted(names) == sorted(PAGES), "PAGES and src/index.html list different pages"

    # Links to the old one-page site (/#programs) go to the new pages.
    old = {p: path(p) for p in PAGES if p != "home"} | {"apply": APPLY}
    forward = "<script>{const t=%s[location.hash.slice(1)];if(t)location.replace(t)}</script>\n" % json.dumps(old)

    for page, block in zip(names, blocks):
        title, desc = PAGES[page]
        nav = re.search(r'data-nav="([^"]+)"', block)
        nav = nav.group(1) if nav else page
        t, d, url = html.escape(title), html.escape(desc), SITE + path(page)
        meta = f"""<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="{'article' if page in ARTICLES else 'website'}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta name="twitter:card" content="summary_large_image">
""" + schema(page, title, desc) + (forward if page == "home" else "")
        out = top + block.replace(" hidden>", ">", 1) + end
        out = re.sub(r'<meta name="robots"[^>]*>\n?', "", out)
        out = re.sub(r"<title>.*?</title>", lambda m: f"<title>{t}</title>", out, count=1)
        out = re.sub(r'<meta name="description"[^>]*>', lambda m: meta, out, count=1)
        out = re.sub(r'href="#([a-z-]+)"', lambda m: f'href="{path(m[1])}"' if m[1] in PAGES else m[0], out)
        out = re.sub(r'(src|href)="([\w-]+\.(?:webp|png|jpg))"', r'\1="/\2"', out)
        out = re.sub(r"url\(([\w-]+\.woff)\)", r"url(/\1)", out)
        if nav != "home":
            out = out.replace(f'<a href="{path(nav)}">', f'<a href="{path(nav)}" aria-current="page">', 1)
        (ROOT / ("index.html" if page == "home" else page + ".html")).write_text(out, encoding="utf-8")

    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{SITE}{path(p)}</loc></url>" for p in PAGES) + "</urlset>\n")
    print("built", len(blocks), "pages")


if __name__ == "__main__":
    main()
