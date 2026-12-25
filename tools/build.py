#!/usr/bin/env python3
"""Builds the whole site from content/ into plain HTML: the home page, the Publications list and its pages,
the Software page, and the simulations.

    python3 tools/build.py            # writes into the site root

Needs the `markdown` package (pip install markdown). Output is ordinary static files; commit them.
"""
import html, json, os, re, shutil
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
# Where the Feedback page sends its notes: the studio server's inbox, read by ISRD support (no email address appears on the site).
FEEDBACK_API = os.environ.get("FEEDBACK_API", "https://writer.isrd.com/api/feedback")
SUPPORT_EMAIL = os.environ.get("SUPPORT_EMAIL", "support@isrd.com")     # the address answers come from
LIBRARY_URL = "https://library.isrd.com/"                                 # the ISRD Library, served by the studio server
STUDIOS_URL = "https://studios.isrd.com/"                                 # the ISRD Studios page: every studio
WRITER_SIGN_IN = "https://writer.isrd.com/"
GAMES_URL = "https://sims.isrd.com/web-player/"                           # the ISRD Simulation Games (with an ISRD account)
NAME = "Interdependent Systems Research and Development"
HEADLINE = "Interdependent Systems R&D"      # the home page's heading (NAME stays the full name in titles and the footer)
TAGLINE = "Engaging and thought-provoking articles, books, simulations, and an AI-assisted writing studio."
PURPOSE = ("ISRD is an applied systems science research and development firm. We research ways to apply the methods of systems science "
           "to the design of educational and productivity tools, including simulations of expert performance. Our primary demonstration "
           "of this approach is the ISRD Writing Studio. The books, articles and simulations made with these tools are shared freely. "
           "We hope this approach helps bring competent systems design to every scale of our society.")
BACKGROUND = ("For a background in systems science, our articles and online courses are a good place to start. Systems science is a "
              "formal discipline, like mathematics or statistics, focused on the patterns that recur in systems at every scale.")
WHY = ("We live in a complex world where countless systems interact continually, in unpredictable (nonlinear) ways. Tools exist that "
       "help make sense of how complexity works. We hope to be a resource for creatives and intellectuals who want to understand how "
       "we can safely change our evolutionary path for the better. Our research methods serve this goal: ISRD specializes in "
       "evolutionary design experimentation, and the tools we develop come from a recurring experimental process.")
# The five doors of the ISRD Studios page: its own words are in ISRD-server-manager, deploy/home-server/site/sites.json. Keep the two alike.
DOORS = [("play", "Play", "Calm adventures where what you learn is really yours."),
         ("learn", "Learn", "See how things work from the inside, starting with the human body."),
         ("make", "Make", "Studios for writing, music, 3D and simulations."),
         ("read", "Read and share", "Books and stories, free to read."),
         ("research", "Research", "Experiments you can try for yourself.")]
CATEGORY = "Article"       # every publication has this category unless its record sets "category"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"
e = html.escape


def data(name):
    return json.loads((CONTENT / "data" / f"{name}.json").read_text(encoding="utf-8"))


ARTICLES, READINGS, PROGRAMS = data("articles"), data("course_readings"), data("programs")
MEDIA, REPORTS, SIMS, SOFTWARE = data("media"), data("reports"), data("simulations"), data("software")
PROGRAM_TITLE = {p["id"]: p["title"] for p in PROGRAMS}
WRITER_URL = next(s["url"] for s in SOFTWARE if s["id"] == "writer")
PUBS = []       # every publication, filled in by the build_* functions below, then listed by build_publications


def pub(slug, title, kind, desc="", year="", detail="", rec=None):
    PUBS.append({"slug": slug, "title": title, "kind": kind, "desc": desc, "year": str(year or ""), "detail": detail,
                 "category": (rec or {}).get("category", CATEGORY), "pinned": bool((rec or {}).get("pinned"))})


def soft_href(s):
    return f'/software/{s["id"]}/'


def contact_line():
    return 'For information about software or access to the beta, <a href="/contact/">send us a note</a>.'


# Old addresses (the previous section layout) are sent to their new home. Used by the 404 page.
REDIRECT = r"""<script>
(function () {
  var p = location.pathname, m, to = "";
  if ((m = p.match(/^\/(?:publications|articles\/reports|courses|research\/papers|research)\/([\w-]+)\/?$/))) to = "/articles/" + m[1] + "/";
  else if (/^\/(publications|courses|research)\/?$/.test(p)) to = "/articles/";
  else if (/^\/media\/?$/.test(p)) to = "/articles/visual-arts/";
  else if (/^\/about\/?$/.test(p)) to = "/";
  if (to && !/[?&]moved=1/.test(location.search)) location.replace(to + "?moved=1");
})();
</script>"""

# Older still: the React site used links like /#/simulations/lorenz. Used by the home page.
HASH_REDIRECT = r"""<script>
(function () {
  var h = location.hash, m, to = "";
  if (h.indexOf("#/") !== 0) return;
  if ((m = h.match(/^#\/simulations\/([\w-]+)/))) to = "/simulations/" + m[1] + "/";
  else if ((m = h.match(/^#\/(?:articles|courses|research|publications\/reports)\/([\w-]+)/))) to = "/articles/" + m[1] + "/";
  else if (/^#\/simulations\b/.test(h)) to = "/simulations/";
  else if (/^#\/media\b/.test(h)) to = "/articles/visual-arts/";
  else if (/^#\/(publications|articles|courses|research)\b/.test(h)) to = "/articles/";
  if (to) location.replace(to);
})();
</script>"""


# ---- shared page frame -------------------------------------------------------------------------------
def page(path, title, body, desc="", mermaid=False, section="", full_title="", head_extra=""):
    cur = lambda s: ' aria-current="page"' if s == section else ""
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title or title + " | ISRD")}</title>
<meta name="description" content="{e(desc or title)}">
<meta name="theme-color" content="#0f6b5c">
<link rel="icon" href="/icon.png" type="image/png">
<link rel="stylesheet" href="/style.css">
<script src="/theme.js"></script>
{head_extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
  <a class="brand" href="/">IS<span>R</span>D</a>
  <nav aria-label="Main"><a href="{STUDIOS_URL}">Studios</a><a href="/articles/"{cur("articles")}>Articles</a><a href="{LIBRARY_URL}"{cur("press")}>Library</a><a href="/simulations/"{cur("simulations")}>Simulations</a><a href="/software/writer/"{cur("writer")}>Writing Studio</a><a href="/contact/"{cur("contact")}>Contact</a><button class="icon-btn" id="themeBtn" type="button" aria-label="Switch color theme">☾</button></nav>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
  <div><strong>ISRD</strong><br>{e(NAME)}</div>
  <div><a href="{STUDIOS_URL}">Studios</a> · <a href="/articles/">Articles</a> · <a href="{LIBRARY_URL}">Library</a> · <a href="/simulations/">Simulations</a> · <a href="/software/writer/">Writing Studio</a><br><a href="/contact/">Contact</a></div>
  <div>© ISRD. All rights reserved.</div>
</div></footer>
{f'<script src="{MERMAID}"></script><script>mermaid.initialize({{startOnLoad:true,theme:matchMedia("(prefers-color-scheme: dark)").matches?"dark":"default"}});</script>' if mermaid else ""}
</body>
</html>
"""
    out = ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")


def head(eyebrow, title, lede="", crumbs=""):
    return f'<div class="pagehead"><div class="wrap">{crumbs}<p class="eyebrow">{e(eyebrow)}</p><h1>{e(title)}</h1>{f"<p class=lede>{e(lede)}</p>" if lede else ""}</div></div>'


def crumbs(*items):
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(f'<a href="{h}">{e(n)}</a>' for n, h in items) + "</nav>"


def tags(ts):
    return "".join(f'<span class="chip">{e(t)}</span>' for t in ts or [])


# ---- markdown ---------------------------------------------------------------------------------------
PUBS_CRUMB = ("Articles", "/articles/")


def href(h):
    """Turns an address from the old section layout into its place under /articles/."""
    h = h.rstrip("/")
    m = re.fullmatch(r"/(?:publications/reports|articles/reports|research/papers|articles|courses|research)/([A-Za-z0-9_-]+)", h)
    if m:
        return f"/articles/{m.group(1)}/"
    m = re.fullmatch(r"/media/([a-z0-9-]+)", h)
    if m:
        return f"/articles/visual-arts/#{m.group(1)}"
    return h + "/" if h.startswith("/") and "." not in h.rsplit("/", 1)[-1] else h


def fix_links(text):
    text = re.sub(r"!\[[^\]]*\]\(/articles/learner_first_header\.png\)\n*", "", text)   # a broken image on the old site too
    text = text.replace("](/articles/systems_science_eras-graphic.png)", "](/media/systems_science_eras-graphic.png)")
    return re.sub(r"\]\((/[^)#\s]*)\)", lambda m: f"]({href(m.group(1))})", text)


def render(md_path, drop_title=True, subtitle=""):
    text = (CONTENT / md_path).read_text(encoding="utf-8")
    if drop_title:
        text = re.sub(r"\A\s*# .*\n", "", text, count=1)
    if subtitle:      # the page header already shows it; the source repeats it as an italic first line
        text = re.sub(r"\A\s*\*" + re.escape(subtitle) + r"\*\s*\n", "", text, count=1)
    text = fix_links(text)
    out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "toc"],
                            extension_configs={"toc": {"toc_depth": "2-3"}})
    has_mermaid = 'class="language-mermaid"' in out
    out = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',
                 lambda m: f'<pre class="mermaid">{m.group(1)}</pre>', out, flags=re.S)
    return out, has_mermaid


def prose(inner):
    return f'<div class="wrap"><article class="prose">{inner}</article></div>'


def byline(top, rec):
    return top.replace("</div></div>", f'<p class="muted byline">{e(rec.get("author", ""))} · {e(str(rec.get("date", "")))}</p></div></div>', 1)


# ---- publications: every kind of writing becomes one page under /articles/ ---------------------------
def build_articles():
    for a in ARTICLES:
        body, m = render(f"articles/{a['file']}", subtitle=a.get("subtitle", ""))
        top = byline(head(f"Article", a["title"], a.get("subtitle", ""), crumbs(PUBS_CRUMB)), a)
        page(f"/articles/{a['slug']}/", a["title"], top + prose(body), a["description"], m, "articles")
        pub(a["slug"], a["title"], "Article", a["description"], a.get("date"), a.get("tag", ""), a)


def build_reports():
    for r in REPORTS:
        body, m = render(f"research/{r['file']}")
        prog = PROGRAM_TITLE.get(r.get("program"), "")
        top = byline(head(f"Research report" + (f" · {prog}" if prog else ""), r["title"], r.get("description", ""), crumbs(PUBS_CRUMB)), r)
        page(f"/articles/{r['slug']}/", r["title"], top + prose(body), r.get("description", ""), m, "articles")
        pub(r["slug"], r["title"], "Research report", r.get("description", ""), r.get("date"), prog, r)
    body, m = render("research/methodology-and-publications.md")
    title, desc = "Research methodology and publications", "Design-based research, and the studies and papers behind it."
    page("/articles/methodology-and-publications/", title, head(f"Research summary", title, desc, crumbs(PUBS_CRUMB)) + prose(body), desc, m, "articles")
    pub("methodology-and-publications", title, "Research summary", desc)


def build_programs():
    for p in PROGRAMS:
        qs = "".join(f"<li>{e(q)}</li>" for q in p["research_questions"])
        tools = "".join(f"<li>{e(t)}</li>" for t in p["tools"])
        sims = "".join(f'<li><a href="/simulations/{s["path"].rsplit("/", 1)[-1]}/">{e(s["label"])}</a>{" <span class=chip>In development</span>" if s.get("status") else ""}</li>'
                       for s in p.get("related_simulators", []))
        rel = "".join(f'<li><a href="/articles/{r["slug"]}/">{e(r["title"])}</a></li>' for r in REPORTS if r.get("program") == p["id"])
        if p.get("report_slug") and not rel:
            rel = f'<li><a href="/articles/{p["report_slug"]}/">Read the report</a></li>'
        product = f'<p><a class="btn primary" href="{WRITER_URL}">{e(p.get("product_label") or "Visit ISRD Writing Studio →")}</a></p>' if p.get("product_url") else ""
        related = "".join(f'<li><a href="{href(r["href"])}">{e(r["label"])}</a></li>' for r in p.get("related", []))
        body = (head(f"Research summary", p["title"], p["subtitle"], crumbs(PUBS_CRUMB)) +
                f'<section><div class="wrap two"><div class="prose"><p>{e(p["description"])}</p>'
                f'{f"<h2>Research questions</h2><ol>{qs}</ol>" if qs else ""}'
                f'{f"<h2>How AI is used</h2><p>{e(p["ai_use"])}</p>" if p.get("ai_use") else ""}{product}</div>'
                f'<aside>{f"<div class=card><h3>Tools</h3><ul>{tools}</ul></div>" if tools else ""}'
                f'{f"<div class=card><h3>Read next</h3><ul>{related}</ul></div>" if related else ""}'
                f'{f"<div class=card><h3>Simulations</h3><ul>{sims}</ul></div>" if sims else ""}'
                f'{f"<div class=card><h3>Reports</h3><ul>{rel}</ul></div>" if rel else ""}</aside></div></section>')
        page(f"/articles/{p['id']}/", p["title"], body, p["description"][:200], section="articles")
        pub(p["id"], p["title"], "Research summary", p["subtitle"], rec=p)


def build_readings():
    for r in sorted(READINGS, key=lambda r: (r["seriesLabel"] != "Systems Science 101", r["seriesLabel"], r["order"])):      # the beginner's series first
        body, m = render(f"courses/{r['file']}")
        top = byline(head(f"Course reading · {r['seriesLabel']}", r["title"], r["description"], crumbs(PUBS_CRUMB)), r)
        page(f"/articles/{r['slug']}/", r["title"], top + prose(body), r["description"], m, "articles")
        pub(r["slug"], r["title"], "Course reading", r["description"], r.get("date"), r["seriesLabel"], r)


def build_media():
    for g in MEDIA:
        out = f'<section><div class="wrap"><p class="lede">{e(g["description"])}</p>'
        for it in g["items"]:
            els = "".join(f"<h4>{e(x['title'])}</h4><p>{e(x['body'])}</p>" for x in it["analysis"].get("elements", []))
            link = f'<p><a href="{href(it["article_link"])}">Related article →</a></p>' if it.get("article_link") else ""
            out += (f'<figure class="art" id="{it["slug"]}"><img src="{it["image"]}" alt="{e(it["title"])}" loading="lazy">'
                    f'<figcaption>{e(it.get("caption", "")).lstrip("🎨 ")}</figcaption></figure>'
                    f'<div class="prose"><h3>{e(it["title"])}</h3><p><em>{e(it["subtitle"])}</em></p><p>{e(it["analysis"]["overview"])}</p>{els}{link}<div>{tags(it.get("tags"))}</div></div>')
        out += "</div></section>"
        title, desc = "Systems science as visual art", "Images that make attractors and feedback visible, with an analysis of each."
        page(f"/articles/{g['id']}/", title, head(f"Visual essay", title, "", crumbs(PUBS_CRUMB)) + out, desc, section="articles")
        pub(g["id"], title, "Visual essay", desc, rec=g)


def pub_rows(items, show_kind=True):
    return '<ul class="rows">' + "".join(
        f'<li><span class="meta">{e(" · ".join(x for x in (p["kind"] if show_kind else "", p["detail"], p["year"]) if x))}</span>'
        f'<a href="/articles/{p["slug"]}/"><strong>{e(p["title"])}</strong></a>'
        f'{f"<span class=muted>{e(p["desc"])}</span>" if p["desc"] else ""}</li>' for p in items) + "</ul>"


def pubs_sorted():
    return sorted(PUBS, key=lambda p: (not p["pinned"], -int(p["year"] or 0)))      # a stable sort: otherwise the order they were built in


# The groups of the Articles page, in order: the kind, its heading, an id to link to, and a line for the reader.
GROUPS = [("Article", "Articles", "articles", ""),
          ("Course reading", "Course readings", "course-readings", "New to systems science? Read these in order. The first three are short."),
          ("Research report", "Research reports", "research-reports", ""),
          ("Research summary", "Research summaries", "research-summaries", "What each research program asks, in a page."),
          ("Visual essay", "Visual essays", "visual-essays", "")]


def build_publications():
    groups = {}
    for p in pubs_sorted():       # a record's own "category" makes a group of its own, after these
        groups.setdefault(p["kind"] if p["category"] == CATEGORY else p["category"], []).append(p)
    known = [g for g in GROUPS if g[0] in groups]
    known += [(k, k + "s", re.sub(r"[^a-z0-9]+", "-", k.lower()), "") for k in groups if k not in {g[0] for g in GROUPS}]
    jump = '<p class="jump">' + " · ".join(f'<a href="#{i}">{e(h)}</a> <span class="muted">{len(groups[k])}</span>' for k, h, i, _ in known) + "</p>"
    body = f'<section class="groups"><div class="wrap">{jump}' + "".join(
        f'<h2 id="{i}">{e(h)}</h2>{f"<p class=muted>{e(line)}</p>" if line else ""}{pub_rows(groups[k], show_kind=False)}' for k, h, i, line in known) + "</div></section>"
    page("/articles/", "Articles", head("ISRD", "Articles", "Articles, course readings, and research reports and summaries. All free to read.") + body,
         "ISRD articles: articles, course readings, and research reports and summaries.", section="articles")


# ---- ISRD Press ---------------------------------------------------------------------------------------
def flush_prose(inner):
    return f'<div class="wrap"><article class="prose flush">{inner}</article></div>'


def build_press():
    body = head("ISRD Library", "Free books by writers who are learning",
                "The ISRD Library, published by ISRD Press, shares the work of people who write with the ISRD Writing Studio, a support environment for learning expert long-form writing. Every work is free to read.") + flush_prose(
        f'<div class="cta"><a class="btn primary" href="{LIBRARY_URL}">Open the ISRD Library →</a></div>'

        "<h2>A launch ramp for new writers</h2>"
        "<p>Writers learn long-form writing in the Studio with the game, the tutorial and the writing tutor, write their first few titles, and share them here for reviews. As their writing grows and their readership builds, they publish their best books in the wider world.</p>"
        "<h2>Read</h2>"
        "<p>Browse stories and books by genre, check one out, and read it online. Some are complete, and some are shared in parts while the author is still writing.</p>"
        "<h2>Help an author improve</h2>"
        "<p>Readers who join a beta leave comments that help the author revise. Authors read every comment, and a short note about where you kept reading or slowed down is a real help.</p>"
        "<h2>Authors</h2>"
        "<p>Every author has a page with a biography, their works and what they are working on. Authors write under their own name or a pen name.</p>"
        "<h2>How each work was made</h2>"
        "<p>Each work states how it was written, from written by the author with coaching, through shared writing, to drafted by AI and revised by the author.</p>"
        "<h2>Success stories</h2>"
        "<p>Books that began in the Studio and are now with publishers or on sale as self-published titles are listed under Success stories, with links to where to buy. ISRD Press publishes a few commercial titles of its own there, as one publisher among many.</p>"
        "<h2>Visit the library</h2>"
        f'<p>The library is open at <a href="{LIBRARY_URL}">library.isrd.com</a>. Anyone can read the works for all ages; '
        f'sign in to read the rest. Writers begin in the <a href="/software/writer/">ISRD Writing Studio</a>.</p>')
    page("/press/", "ISRD Library", body, "The ISRD Library: stories and books written with the ISRD Writing Studio, free to read.", section="press")


# ---- software -----------------------------------------------------------------------------------------
def soft_cards():
    out = ""
    for s in SOFTWARE:
        tag = '<span class="tag live">Live</span>' if s.get("live") else '<span class="tag soon">Moving to a new server</span>'
        out += (f'<a class="card" id="{s["id"]}" href="{soft_href(s)}">{tag}<span class="meta">{e(s["url"].split("//", 1)[-1].rstrip("/"))}</span>'
                f'<h3>{e(s["title"])}</h3><p>{e(s["description"])}</p><span class="go">About it →</span></a>')
    return f'<div class="grid">{out}</div>'


def build_software():
    crumb = crumbs(("Software", "/software/"))
    page("/software/", "Software", head("ISRD", "Software", "The apps we build, each on its own site.") +
         f'<section><div class="wrap">{soft_cards()}<p class="muted" style="margin-top:1.6em">See everything on the <a href="{STUDIOS_URL}">ISRD Studios</a> page. {contact_line()}</p></div></section>',
         "ISRD software: the Writing Studio and Bison Island Studios.", section="software")
    for s in SOFTWARE:
        host = s["url"].split("//", 1)[-1].rstrip("/")
        body, m = render(f"software/{s['file']}")
        top = ""
        if s["id"] == "writer":
            top = writer_cta()
            access = writer_cta() + f'<p class="muted">Already a member? <a href="{WRITER_SIGN_IN}">Sign in to the Writing Studio</a>.</p>'
        elif s.get("live"):
            access = f'<p><a class="btn primary" href="{s["url"]}">Open {e(s["title"])} →</a></p><p class="muted">{contact_line()}</p>'
        else:       # the stub: shown until the app is being served at its address
            access = (f'<p><span class="tag soon">Moving to a new server</span></p><p>It will open at {e(host)} once the move is finished.</p>'
                      f'<p class="muted">{contact_line()}</p>')
        video = (f'<div class="video"><iframe src="{e(s["video"])}" title="{e(s["title"])}: a short tour" loading="lazy" allowfullscreen></iframe></div>'
                 if s.get("video") else "")                       # a tour video: add "video": "<embed address>" to its record in software.json
        page(soft_href(s), s["title"], head("Software · " + host, s["title"], s.get("tagline", ""), crumb) +
             prose(top + video + body + f'<h2>Get started</h2>{access}'), s["description"], m, "writer" if s["id"] == "writer" else "software")


def writer_cta():
    """Start a trial, Subscribe, Sign in. Trials and subscriptions are arranged through the Contact page until they can be bought here."""
    return ('<div class="cta">'
            '<a class="btn primary" href="/contact/?about=studio&amp;note=I%20would%20like%20a%20trial%20of%20the%20Writing%20Studio.">Start a trial</a>'
            '<a class="btn ghost" href="/contact/?about=billing&amp;note=I%20would%20like%20to%20subscribe%20to%20the%20Writing%20Studio.">Subscribe</a>'
            f'<a class="btn ghost" href="{WRITER_SIGN_IN}">Sign in</a></div>'
            '<p class="muted">Trials and subscriptions are arranged personally for now: send the note, and we set up your account and reply.</p>')


def game_cta():
    """The home page button for the game. It opens the game itself once it is live; until then, its landing page."""
    g = next(s for s in SOFTWARE if s["id"] == "games")
    return (f'<div class="cta"><a class="btn primary" href="{g["url"] if g.get("live") else soft_href(g)}">Writing game at {e(g["title"])} →</a></div>'
            f'<p class="purpose contact">{e(g["title"])} is a subsidiary of ISRD.</p>')


# ---- home ---------------------------------------------------------------------------------------------
def build_home():
    link = "our articles and online courses"
    assert link in BACKGROUND, "the home page links these words to the course readings"
    background = e(BACKGROUND).replace(link, f'our <a href="/articles/">articles</a> and <a href="/articles/#course-readings">online courses</a>')
    doors = "".join(f'<li><a href="{STUDIOS_URL}#{i}"><strong>{e(n)}</strong></a><span>{e(line)}</span></li>' for i, n, line in DOORS)
    body = (f'<div class="hero"><div class="wrap"><p class="eyebrow">ISRD</p><h1 class="name">{e(HEADLINE)}</h1><p class="lede">{e(TAGLINE)}</p>'
            f'<div class="cta first"><a class="btn primary" href="{STUDIOS_URL}">Open the studios</a><a class="btn ghost" href="/articles/">Read the articles</a></div>'
            f'<p class="purpose">{e(PURPOSE)}</p><p class="purpose more">{background}</p></div></div>'
            f'<section class="doors"><div class="wrap"><h2>What you can do here</h2><ul class="principles">{doors}</ul></div></section>'
            f'<section class="why"><div class="wrap"><h2>Why interdependent systems?</h2><p class="purpose">{e(WHY)} '
            f'<a href="/articles/design-experiments/">How a design experiment works →</a></p></div></section>'
            f'<section class="alt"><div class="wrap"><h2>{e(CATEGORY)}s</h2>{pub_rows(pubs_sorted()[:8])}'
            f'<p style="margin-top:1.4em"><a href="/articles/">All {len(PUBS)} articles and reports →</a></p></div></section>')
    page("/", NAME, body, f"ISRD: {NAME}. {TAGLINE}", full_title=f"ISRD: {NAME}", head_extra=HASH_REDIRECT)


# ---- simulations --------------------------------------------------------------------------------------
def build_simulations():
    cards = ""
    for s in sorted(SIMS, key=lambda s: bool(s.get("status"))):      # those still in development come last
        dev = s.get("status")
        tag = f'<span class="tag soon">{e(dev)}</span>' if dev else '<span class="tag live">Interactive</span>'
        cards += (f'<a class="card" href="/simulations/{s["id"]}/">{tag}<span class="meta">{e(s["concept"])}</span><h3>{e(s["title"])}</h3>'
                  f'<p>{e(s["description"])}</p><span class="go">{"Read about it" if dev else "Run it"} →</span></a>')
    page("/simulations/", "Simulations", head("ISRD Simulations", "Systems you can run",
         "Interactive models of feedback, emergence, chaos, network spread and regulatory capture. Change a parameter and watch the system respond.") +
         f'<section><div class="wrap"><div class="grid">{games_card()}{cards}</div>'
         '</div></section>',
         "Interactive systems-science simulations and games.", section="simulations")


def games_card():
    return (f'<a class="card" href="{GAMES_URL}"><span class="tag soon">Beta</span><span class="meta">Games · for Writing Studio members</span>'
            '<h3>ISRD Simulation Games</h3><p>Play through how systems behave: make a move, watch the system answer, and learn the pattern by playing it.</p>'
            '<span class="go">Play →</span></a>')


ERA = {3: "Era 3: Complexity and chaos", 4: "Era 4: Networked complexity", 5: "Era 5: Entanglement"}
NATIVE = {"boids", "feedback", "lorenz", "era4-network", "era5-entanglement", "regulatory-capture"}


def build_postviral():
    s = next(x for x in SIMS if x["id"] == "postviral")
    body = (head("Simulation · " + f'{ERA.get(s["era"], "")} · {s["concept"]}', s["title"], "", crumbs(("Simulations", "/simulations/")))
            + (CONTENT / "postviral-body.html").read_text(encoding="utf-8"))
    page("/simulations/postviral/", s["title"], body, s["description"][:200], section="simulations")


def build_sim_pages():
    for s in SIMS:
        if s["id"] == "postviral":
            continue
        meta = f'{ERA.get(s["era"], "")} · {s["concept"]}'
        crumb = crumbs(("Simulations", "/simulations/"))
        if s["id"] in NATIVE:
            stage = ('<section><div class="wrap"><div id="sim-app" data-sim="%s"><p class="muted">Loading the simulation…</p></div>'
                     '<noscript><p>This simulation needs JavaScript.</p></noscript>'
                     '<div class="prose simnote"><h2>About this model</h2><p>%s</p></div></div></section>'
                     '<script type="module" src="/simulations/js/runner.js"></script>') % (s["id"], e(s["description"]))
        else:
            stage = ('<section><div class="wrap"><div class="prose simnote"><p>%s</p><p class="muted">This model is still in development.</p></div></div></section>'
                     % e(s["description"]))
        page(f"/simulations/{s['id']}/", s["title"], head("Simulation · " + meta, s["title"], "", crumb) + stage, s["description"][:200], section="simulations")


def build_404():
    body = (head("Not found", "That page has moved or does not exist", "Try one of these.") +
            '<section><div class="wrap"><div class="cta"><a class="btn primary" href="/">Home</a><a class="btn ghost" href="/articles/">Articles</a>'
            f'<a class="btn ghost" href="{STUDIOS_URL}">Studios</a></div></div></section>')
    page("/__404__/", "Page not found", body, "Page not found", head_extra=REDIRECT)
    out = ROOT / "__404__" / "index.html"
    (ROOT / "404.html").write_text(out.read_text(encoding="utf-8"), encoding="utf-8")
    shutil.rmtree(ROOT / "__404__")


# The page a Cloudflare Worker sends visitors to when the studio's server (writer/games/mcp.isrd.com, at home) cannot be reached.
# It lives here, on GitHub Pages, so it stays up when that server is down. ?from=<address> is where they were going: the page
# checks that address's /api/health every 20 seconds (the Worker allows this one cross-site check) and goes back as soon as it answers.
# The Worker: ISRD-writing-studio/deploy/home-server/cloudflare/.
OFFLINE_HEAD = '<meta name="robots" content="noindex">'
OFFLINE_JS = r"""<script>
(function () {
  var from = null, st = document.getElementById("offline-status"), back = document.getElementById("offline-back");
  try {
    var u = new URL(new URLSearchParams(location.search).get("from") || "");
    if (u.protocol === "https:" && /^(writer|games|library|press|mcp|studios|home|sims|sandbox|labs|tutor|systems|edu|explore|media)\.isrd\.com$/.test(u.hostname)) from = u;   // only our own addresses
  } catch (e) {}
  if (!from) { st.textContent = "Try the link you followed again in a few minutes."; return; }
  back.href = from.href; back.style.display = "";
  var tries = 0;
  function check() {
    tries++;
    fetch(from.origin + "/api/health", { mode: "cors", cache: "no-store" })
      .then(function (r) { if (r.ok) { st.textContent = "It's back. Taking you there…"; location.replace(from.href); } else wait(); })
      .catch(wait);
  }
  function wait() {
    st.textContent = "Still offline. Checked " + new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }) +
      "; checking again every 20 seconds. You can leave this page open.";
    setTimeout(check, tries < 90 ? 20000 : 120000);
  }
  check();
})();
</script>"""


CONTACT_JS = r"""<script>
(function () {
  var API = "__API__", KEY = "isrd-feedback-draft", NEEDS_EMAIL = ["studio", "billing"];
  var f = document.getElementById("fb"), msg = document.getElementById("fb-msg"), say = document.getElementById("fb-say"), btn = document.getElementById("fb-send");
  var hint = document.getElementById("fb-email-hint"), mark = document.getElementById("fb-email-mark");
  var q = new URLSearchParams(location.search), about = q.get("about");
  var note = q.get("note"); if (note && !msg.value) msg.value = note.slice(0, 500);
  if (about && f.topic.querySelector('option[value="' + about.replace(/[^a-z]/g, "") + '"]')) f.topic.value = about;
  var from = q.get("page") || (document.referrer.indexOf(location.origin) === 0 ? document.referrer.slice(location.origin.length) : "");
  try { var d = JSON.parse(localStorage.getItem(KEY) || "null"); if (d && d.message) { msg.value = d.message; f.name.value = d.name || ""; f.email.value = d.email || ""; } } catch (e) {}
  var needsEmail = function () { return NEEDS_EMAIL.indexOf(f.topic.value) >= 0; };
  var showEmail = function () {          // an email is needed for the studio and for subscriptions; for the rest it is the person's choice
    var need = needsEmail(); f.email.required = need; mark.hidden = !need;
    hint.textContent = need ? hint.dataset.need : hint.dataset.choice;
  };
  showEmail(); f.topic.addEventListener("change", showEmail);
  var keep = function () { try { localStorage.setItem(KEY, JSON.stringify({ message: msg.value, name: f.name.value, email: f.email.value })); } catch (e) {} };
  f.addEventListener("input", keep);
  var resting = "The contact form is resting for a moment. Your note is kept on this device; please send it again a little later.";
  f.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (!f.name.value.trim()) { say.textContent = "Please add your name."; f.name.focus(); return; }
    if (needsEmail() && !f.email.value.trim()) { say.textContent = "Please add your email address, so we can answer you."; f.email.focus(); return; }
    if (!msg.value.trim()) { say.textContent = "Write your note first."; msg.focus(); return; }
    btn.disabled = true; say.textContent = "Sending…";
    var body = { message: msg.value, topic: f.topic.value, name: f.name.value, email: f.email.value, website: f.website.value, page: from.slice(0, 300) };
    fetch(API, { method: "POST", headers: { "Content-Type": "text/plain" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, status: r.status, j: j }; }); })
      .then(function (x) {
        btn.disabled = false;
        if (x.ok) { try { localStorage.removeItem(KEY); } catch (e) {} f.reset(); say.textContent = ""; f.hidden = true; document.getElementById("fb-done").hidden = false; return; }
        if (x.status >= 500) { say.textContent = resting; return; }
        say.textContent = (x.j && x.j.error) || "Please check your note and send it again.";
      })
      .catch(function () { btn.disabled = false; say.textContent = resting; });
  });
})();
</script>"""

MOVED_TO_CONTACT = """<script>location.replace("/contact/" + location.search);</script>"""


def build_contact():
    topics = (("website", "The website"), ("article", "An article"), ("library", "The library"), ("studio", "A studio"),
              ("billing", "Subscriptions and billing"), ("other", "Something else"))
    body = (head("ISRD", "Contact", "Questions, ideas, a trial of the Writing Studio, or a comment on what you read: a person reads every note.") +
            '<section><div class="wrap"><form id="fb" class="form" novalidate>'
            '<label>About<select name="topic">' + "".join(f'<option value="{k}">{e(v)}</option>' for k, v in topics) + '</select></label>'
            '<label>Your name<input name="name" type="text" maxlength="80" autocomplete="name" required></label>'
            '<label><span>Email <span class="muted" id="fb-email-mark" hidden>(needed to answer you)</span></span><input name="email" type="email" maxlength="200" autocomplete="email">'
            '<span class="muted small" id="fb-email-hint" '
            f'data-need="We answer from {e(SUPPORT_EMAIL)} about trials, subscriptions and the studios." '
            f'data-choice="Leave it empty for a general response, or add it for a personal answer from {e(SUPPORT_EMAIL)}."></span></label>'
            '<label>Your note<textarea id="fb-msg" name="message" rows="8" maxlength="5000" required></textarea></label>'
            '<label class="trap" aria-hidden="true">Website<input name="website" type="text" tabindex="-1" autocomplete="off"></label>'
            '<div class="cta"><button class="btn primary" id="fb-send" type="submit">Send</button></div>'
            '<p id="fb-say" class="muted" role="status" aria-live="polite"></p></form>'
            '<div id="fb-done" hidden><h2>Thank you!</h2><p>Your note is on its way to our support team.</p>'
            '<div class="cta"><a class="btn primary" href="/">ISRD home</a><a class="btn ghost" href="/contact/">Send another note</a></div></div>'
            '</div></section>' + CONTACT_JS.replace("__API__", FEEDBACK_API))
    page("/contact/", "Contact", body, "Contact ISRD: questions, ideas, trials of the Writing Studio, and comments on the website, articles and library.", section="contact")
    page("/feedback/", "Contact", head("ISRD", "Contact", "This page has moved to the Contact page.") +
         '<section><div class="wrap"><p><a class="btn primary" href="/contact/">Go to Contact</a></p></div></section>',
         "Contact ISRD", head_extra=MOVED_TO_CONTACT)       # old links (the studio's sign-in screen, older pages) still arrive


def build_offline():
    body = (head("Back soon", "The server is offline for a moment",
                 "The ISRD Writing Studio and Bison Island run on ISRD's own server, which is restarting or being updated. "
                 "Your work is saved on it and will be there when it returns.") +
            '<section><div class="wrap"><p id="offline-status" class="muted" role="status" aria-live="polite">Checking…</p>'
            '<div class="cta"><a class="btn primary" id="offline-back" href="/" style="display:none">Try again now</a>'
            '<a class="btn ghost" href="/">ISRD home</a></div>'
            '</div></section>' + OFFLINE_JS)
    page("/offline/", "Back soon", body, "The ISRD server is offline for a moment", head_extra=OFFLINE_HEAD)


if __name__ == "__main__":
    shutil.rmtree(ROOT / "articles", ignore_errors=True)      # so a removed publication does not leave its page behind
    for fn in (build_articles, build_reports, build_programs, build_readings, build_media, build_publications, build_press, build_software,
               build_home, build_simulations, build_sim_pages, build_postviral, build_404, build_offline, build_contact):
        fn()
    print(f"built {len(PUBS)} publications, {len(SOFTWARE)} software entries, {len(SIMS)} simulations")
