#!/usr/bin/env python3
"""Builds the whole site from content/ into plain HTML: the home page, Titles, 3D Studio, Technology, Articles,
Background (every systems-science article, report and course reading), Participate, About, and the simple simulations.

    python3 tools/build.py            # writes into the site root

Needs the `markdown` package (pip install markdown). Output is ordinary static files; commit them.
"""
import html, json, os, re, shutil
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
# Where the contact form sends its notes: the studio server's inbox, read by ISRD support (no email address appears on the site).
FEEDBACK_API = os.environ.get("FEEDBACK_API", "https://writer.isrd.com/api/feedback")
SUPPORT_EMAIL = os.environ.get("SUPPORT_EMAIL", "support@isrd.com")     # the address answers come from
LIBRARY_URL = "https://library.isrd.com/"                                 # the ISRD Library, served by the studio server
STUDIOS_URL = "https://studios.isrd.com/"                                 # the All studios page (older format, kept for its ideas)
SANDBOX_URL = "https://sandbox.isrd.com/"
WRITER_SIGN_IN = "https://writer.isrd.com/"                               # signing in to the Writing Studio itself (its own page only)
# The Sign in button in the menu: the one ISRD sign-in page, then the All studios page. account.js makes it come back to the page it was
# pressed on (except from the home page), and shows the person's name in its place once they are signed in.
SIGN_IN = "https://writer.isrd.com/signin/?next=https%3A%2F%2Fstudios.isrd.com%2F"
NAME = "Interactive Simulation Research and Development"
HEADLINE = "Simulations for High Engagement Learning and Development"
TAGLINE = "Simulations for high engagement learning and development."
COPYRIGHT = "© 2026 Kurt Rowley, PhD, ISRD. All rights reserved."
HERO = ["ISRD is a simulation R&D group. We produce tools to build titles you can explore and learn from. This includes three types "
        "of simulations: simple one-page simulations, 3D visualization simulations, and first-person immersive learning adventure simulations.",
        "Our work is grounded in systems science and cognitive neuroscience research. Systems science reveals the patterns that turn up "
        "everywhere, in nature and in the world we build. Cognitive science shows us how to give learners the right support at the right "
        "time, and how to develop real human performance.",
        "Simulators have long been known as good trainers, but only when they are designed well, and design is where we excel. "
        "Our simulations can cover almost any topic: exploring a reef, mastering complex workplace skills, personal development, or "
        "simulated civilizations across time and space. They can be gamified when that suits the training or educational need.",
        "They run on our own 3D graphics simulation engine, built on WebGPU and WebGL, which works in most browsers on most platforms. "
        "Its just-in-time rendering lets authors build new simulation levels quickly."]
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Space+Grotesk:wght@500;700&amp;display=swap">')
e = html.escape


def data(name):
    return json.loads((CONTENT / "data" / f"{name}.json").read_text(encoding="utf-8"))


ARTICLES, READINGS, PROGRAMS = data("articles"), data("course_readings"), data("programs")
MEDIA, REPORTS, SIMS, SOFTWARE = data("media"), data("reports"), data("simulations"), data("software")
PROGRAM_TITLE = {p["id"]: p["title"] for p in PROGRAMS}
WRITER_URL = next(s["url"] for s in SOFTWARE if s["id"] == "writer")
BG = {}         # every Background item by slug, filled in by the build_* functions below, then shelved by build_background

# The founder's short bio, shown on the last Background shelf above his retrospective article.
FOUNDER_BIO = ("Kurt Rowley, PhD, runs ISRD, Interactive Simulation Research and Development, a personal research practice begun in 2024. "
               "He holds a doctorate in instructional systems from Florida State University, an MBA and a degree in economics. He has been a "
               "software developer, a company founder and an educational researcher. His published work covers intelligent writing tutors, "
               "instructional design and systems approaches to education, including classroom studies of writing tutors developed with the Air "
               "Force’s Armstrong Laboratory and training development (instructional design) research conducted for the US Navy. He is currently "
               "focused on the use of AI in instructional simulations for learning and development applications in education and training.")

# The shelves of the Background page, in order: heading, a line for the reader, the items on it, and what is coming.
# An item that is on no shelf goes on "More reading" at the end, so nothing is lost.
SHELVES = [
    ("Foundations", "Where to begin: what systems science is, and the patterns it finds everywhere.",
     ["systems-science-eras", "pattern-is-the-message", "capability-without-stewardship", "isrd-background-research", "how-simulations-alter-the-human-brain", "visual-arts"], []),
    ("Methods", "How the work is done.",
     ["the-tools-are-the-argument", "attractor-engineering-framework"], []),
    ("Learning and writing", "How people learn complex things, and how writing can help.",
     ["learner-first-systemic-learning", "reader-first-intro", "for-creators"], []),
    ("Simulation design", "How an ISRD simulation is designed to teach.",
     ["interactive-learning-for-a-complex-world"], [("The simulation decides, the AI speaks", "Characters with a live AI voice, inside a model that keeps what is true."),
          ("A curriculum inside a story", "Missions that each carry a systems pattern, checked before anyone plays them."),
          ("One simulator, from a phone to a big screen", "The same title on one screen or many.")]),
    ("Graphic design", "How the worlds of the titles are drawn.",
     [], [("How the graphics are made", "Worlds, people and ships generated just in time, on the graphics card."),
          ("Designing with the 3D Studio", "From a few words to an approved model in the shared library.")]),
    ("Research programs", "The design experiments ISRD runs, and the questions behind them.",
     ["design-experiments", "designing-toward-a-theory", "methodology-and-publications",
      "writing-with-ai", "reader-first-writing-system", "literary-systemics", "global-futurism"],
     [("ISRD Writing Studio", "Writing is ISRD's first application area. This long-running design experiment began as a simulation of how expert "
       "writers work and grew into a writing tool as well. Its building blocks are planned to become a learning simulation, with the tool "
       "still there for real writing afterward. Technology release on the way.", "/software/writer/", "Research program · Technology release on the way"),
      ("The design experiments", "An overview of the experiments under way, from the Writing Studio to the Shuttlecraft Adventure.")]),
    ("Research reports", "Longer studies of big questions.",
     ["evolutionary-futurism-overview", "human-spiritual-systems-overview", "science-and-religion", "are-we-alone"], []),
    ("Course readings", "New to systems science? Read these in order. The first three are short.", "readings", []),
    ("About the ISRD founder", FOUNDER_BIO, ["the-long-way-to-simulation"], []),
]

# The lead article on the Articles page, shown beside the articles it refers to (its "related" list in articles.json).
LEAD_ARTICLE = "interactive-learning-for-a-complex-world"

# Two more that will complete that set: each is listed as coming until it is written.
LEAD_COMING = [("Method", "How ISRD designs a simulation",
                "Each step of our method and the research behind it, in one place: the source for the descriptions elsewhere on this site."),
               ("Example", "Inside an ISRD simulation",
                "A closer look at how one of our simulations works, from the pattern underneath to what the player sees. Preliminary, until the first title is out.")]

# The other studio articles on the way.
STUDIO_ARTICLES = [("Education", "ISRD in education and organizations",
                    "Uses of ISRD's studios and titles in STEAM learning, mostly after high school, and in companies, public agencies and organizations."),
                   ("Studio", "Why ISRD is a simulation studio",
                    "What “interactive simulation” means here, why the player gains the skill, and why the studio builds tools and titles together."),
                   ("Technology", "Three engines, three kinds of simulation",
                    "Simple one-page simulations, 3D visualization and first-person adventures: what each engine does, and what each needs to run."),
                   ("Titles", "The Shuttlecraft Adventure, the first title",
                    "What an exploration and flight simulator can teach, through one mission.")]


def item(slug, title, kind, desc="", year="", detail=""):
    BG[slug] = {"slug": slug, "title": title, "kind": kind, "desc": desc, "year": str(year or ""), "detail": detail}


# Old addresses are sent to their new home. Used by the 404 page.
REDIRECT = r"""<script>
(function () {
  var p = location.pathname, m, to = "";
  if ((m = p.match(/^\/(?:publications|articles\/reports|courses|research\/papers|research)\/([\w-]+)\/?$/))) to = "/background/" + m[1] + "/";
  else if (/^\/(publications|courses|research)\/?$/.test(p)) to = "/background/";
  else if (/^\/media\/?$/.test(p)) to = "/background/visual-arts/";
  if (to && !/[?&]moved=1/.test(location.search)) location.replace(to + "?moved=1");
})();
</script>"""

# Older still: the React site used links like /#/simulations/lorenz. Used by the home page.
HASH_REDIRECT = r"""<script>
(function () {
  var h = location.hash, m, to = "";
  if (h.indexOf("#/") !== 0) return;
  if ((m = h.match(/^#\/simulations\/([\w-]+)/))) to = "/simulations/" + m[1] + "/";
  else if ((m = h.match(/^#\/(?:articles|courses|research|publications\/reports)\/([\w-]+)/))) to = "/background/" + m[1] + "/";
  else if (/^#\/simulations\b/.test(h)) to = "/simulations/";
  else if (/^#\/media\b/.test(h)) to = "/background/visual-arts/";
  else if (/^#\/(publications|articles|courses|research)\b/.test(h)) to = "/background/";
  if (to) location.replace(to);
})();
</script>"""

LOGO = ('<svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><circle cx="17" cy="17" r="7" fill="#F2A541"/>'
        '<ellipse cx="17" cy="17" rx="15" ry="6" fill="none" stroke="#6CC4D9" stroke-width="1.6" transform="rotate(-20 17 17)"/></svg>')

NAV = [("Simulations", "/titles/", "titles"), ("3D Studio", "/studio/", "studio"),
       ("Articles", "/articles/", "articles"), ("Participate", "/participate/", "participate")]


# ---- shared page frame -------------------------------------------------------------------------------
def page(path, title, body, desc="", mermaid=False, section="", full_title="", head_extra=""):
    cur = lambda s: ' aria-current="page"' if s == section else ""
    nav = "".join(f'<a href="{h}"{cur(s)}>{e(n)}</a>' for n, h, s in NAV)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title or title + " | ISRD")}</title>
<meta name="description" content="{e(desc or title)}">
<meta name="theme-color" content="#0D1422">
<link rel="icon" href="/icon.png" type="image/png">
{FONTS}
<link rel="stylesheet" href="/style.css">
<script src="/account.js" defer></script>
{head_extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
  <a class="brand" href="/">{LOGO}<span class="brandtext"><b>ISRD</b><small>{e(NAME)}</small></span></a>
  <div class="navrow"><nav aria-label="Main">{nav}</nav><a class="signin" data-account href="{SIGN_IN}">Sign in</a></div>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap cols">
  <div><b class="fname">ISRD</b><span>{e(NAME)}</span><span>{e(TAGLINE)}</span></div>
  <div><b>ISRD</b><a href="/about/">About</a><a href="/articles/#background">Background</a><a href="/participate/#contact">Contact</a><a href="/simulations/">Simple simulations</a></div>
  <div><b>More from ISRD</b><a href="{WRITER_URL}">Writing Studio</a><a href="{LIBRARY_URL}">Library</a><a href="{SANDBOX_URL}">Sandboxes</a><a href="{STUDIOS_URL}">All studios</a></div>
</div><div class="copy">{e(COPYRIGHT)}</div></footer>
{f'<script src="{MERMAID}"></script><script>mermaid.initialize({{startOnLoad:true,theme:"default"}});</script>' if mermaid else ""}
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


def sec(inner, cls=""):
    return f'<section{f' class="{cls}"' if cls else ""}><div class="wrap">{inner}</div></section>'


def sec_title(t, sub=""):
    return f'<div class="sectitle"><h2>{e(t)}</h2>{f"<p>{e(sub)}</p>" if sub else ""}</div>'


def card(tag, title, text, link="", cls=""):
    more = f'<a class="go" href="{link[1]}">{e(link[0])} →</a>' if link else ""
    return f'<div class="card{(" " + cls) if cls else ""}"><span class="meta">{e(tag)}</span><h3>{e(title)}</h3><p>{e(text)}</p>{more}</div>'


def grid(cards, cls="grid"):
    return f'<div class="{cls}">{"".join(cards)}</div>'


def btn(label, href_, primary=True):
    return f'<a class="btn {"primary" if primary else "ghost"}" href="{href_}">{e(label)}</a>'


# ---- markdown ---------------------------------------------------------------------------------------
BG_CRUMB = ("Articles", "/articles/")
BG_SECTION = "/articles/#background"       # the Background section of the Articles page


def href(h):
    """Turns an address from an older section layout into its place under /background/."""
    h = h.rstrip("/")
    m = re.fullmatch(r"/(?:publications/reports|articles/reports|research/papers|articles|courses|research)/([A-Za-z0-9_-]+)", h)
    if m:
        return f"/background/{m.group(1)}/"
    m = re.fullmatch(r"/media/([a-z0-9-]+)", h)
    if m:
        return f"/background/visual-arts/#{m.group(1)}"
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
    return top.replace("</div></div>", f'<p class="byline">{e(rec.get("author", ""))} · {e(str(rec.get("date", "")))}</p></div></div>', 1)


def bg_page(slug, title, body, desc, mermaid=False):
    page(f"/background/{slug}/", title, body, desc, mermaid, "articles")


# ---- Background: every kind of systems-science writing becomes one page under /background/ -----------
def article_cards(slugs):
    recs = {a["slug"]: a for a in ARTICLES}
    return [card("Article · " + recs[s]["tag"], recs[s]["title"], recs[s].get("summary") or recs[s]["description"],
                 ("Read the article", f"/background/{s}/")) for s in slugs]


def read_alongside(a):
    """Under an article: the other articles it refers to, from its "related" list."""
    return sec(sec_title("Read alongside") + grid(article_cards(a["related"])), "alt") if a.get("related") else ""


def build_articles():
    for a in ARTICLES:
        body, m = render(f"articles/{a['file']}", subtitle=a.get("subtitle", ""))
        lead = a["slug"] == LEAD_ARTICLE
        top = byline(head(f"Article · {a['tag']}" if lead else "Background · Article", a["title"], a.get("subtitle", ""),
                          crumbs(BG_CRUMB) if lead else crumbs(BG_CRUMB, ("Background", BG_SECTION))), a)
        bg_page(a["slug"], a["title"], top + prose(body) + read_alongside(a), a["description"], m)
        item(a["slug"], a["title"], "Article", a["description"], a.get("date"), a.get("tag", ""))


def build_reports():
    for r in REPORTS:
        body, m = render(f"research/{r['file']}")
        prog = PROGRAM_TITLE.get(r.get("program"), "")
        top = byline(head("Background · Research report" + (f" · {prog}" if prog else ""), r["title"], r.get("description", ""), crumbs(BG_CRUMB, ("Background", BG_SECTION))), r)
        bg_page(r["slug"], r["title"], top + prose(body), r.get("description", ""), m)
        item(r["slug"], r["title"], "Research report", r.get("description", ""), r.get("date"), prog)
    body, m = render("research/methodology-and-publications.md")
    title, desc = "Research methodology and publications", "Design-based research, and the studies and papers behind it."
    bg_page("methodology-and-publications", title, head("Background · Research summary", title, desc, crumbs(BG_CRUMB, ("Background", BG_SECTION))) + prose(body), desc, m)
    item("methodology-and-publications", title, "Research summary", desc)


def build_programs():
    for p in PROGRAMS:
        qs = "".join(f"<li>{e(q)}</li>" for q in p["research_questions"])
        tools = "".join(f"<li>{e(t)}</li>" for t in p["tools"])
        rel = "".join(f'<li><a href="/background/{r["slug"]}/">{e(r["title"])}</a></li>' for r in REPORTS if r.get("program") == p["id"])
        if p.get("report_slug") and not rel:
            rel = f'<li><a href="/background/{p["report_slug"]}/">Read the report</a></li>'
        product = f'<p><a class="btn primary" href="{WRITER_URL}">{e(p.get("product_label") or "Visit ISRD Writing Studio →")}</a></p>' if p.get("product_url") else ""
        related = "".join(f'<li><a href="{href(r["href"])}">{e(r["label"])}</a></li>' for r in p.get("related", []))
        body = (head("Background · Research program", p["title"], p["subtitle"], crumbs(BG_CRUMB, ("Background", BG_SECTION))) +
                f'<section><div class="wrap two"><div class="prose"><p>{e(p["description"])}</p>'
                f'{f"<h2>Research questions</h2><ol>{qs}</ol>" if qs else ""}'
                f'{f"<h2>How AI is used</h2><p>{e(p["ai_use"])}</p>" if p.get("ai_use") else ""}{product}</div>'
                f'<aside>{f"<div class=card><h3>Tools</h3><ul>{tools}</ul></div>" if tools else ""}'
                f'{f"<div class=card><h3>Read next</h3><ul>{related}</ul></div>" if related else ""}'
                f'{f"<div class=card><h3>Reports</h3><ul>{rel}</ul></div>" if rel else ""}</aside></div></section>')
        bg_page(p["id"], p["title"], body, p["description"][:200])
        item(p["id"], p["title"], "Research program", p["subtitle"])


def build_readings():
    for r in sorted(READINGS, key=lambda r: (r["seriesLabel"] != "Systems Science 101", r["seriesLabel"], r["order"])):      # the beginner's series first
        body, m = render(f"courses/{r['file']}")
        top = byline(head(f"Background · Course reading · {r['seriesLabel']}", r["title"], r["description"], crumbs(BG_CRUMB, ("Background", BG_SECTION))), r)
        bg_page(r["slug"], r["title"], top + prose(body), r["description"], m)
        item(r["slug"], r["title"], "Course reading", r["description"], r.get("date"), r["seriesLabel"])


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
        bg_page(g["id"], title, head("Background · Visual essay", title, "", crumbs(BG_CRUMB, ("Background", BG_SECTION))) + out, desc)
        item(g["id"], title, "Visual essay", desc)


def bg_rows(items):
    return '<ul class="rows">' + "".join(
        f'<li><span class="meta">{e(" · ".join(x for x in (p["kind"], p["detail"], p["year"]) if x))}</span>'
        f'<a href="/background/{p["slug"]}/"><strong>{e(p["title"])}</strong></a>'
        f'{f"<span class=muted>{e(p["desc"])}</span>" if p["desc"] else ""}</li>' for p in items) + "</ul>"


def coming_rows(items):
    """Entries that are not Background pages: a "Coming" line, or (with an address) a link to a page elsewhere."""
    return "".join(f'<li class="coming"><span class="meta">Coming</span><strong>{e(x[0])}</strong><span class="muted">{e(x[1])}</span></li>' for x in items if len(x) == 2)


def linked_rows(items):
    return "".join(f'<li><span class="meta">{e(x[3])}</span><a href="{x[2]}"><strong>{e(x[0])}</strong></a><span class="muted">{e(x[1])}</span></li>' for x in items if len(x) == 4)


BG_HTML = ""      # the Background section, made by build_background and shown on the Articles page


def build_background():
    shelves, used = [], set()
    for name, line, slugs, coming in SHELVES:
        if slugs == "readings":
            slugs = [s for s, p in BG.items() if p["kind"] == "Course reading"]
        missing = [s for s in slugs if s not in BG]
        assert not missing, f"Background shelf {name!r} names items that do not exist: {missing}"
        used.update(slugs)
        shelves.append((name, line, [BG[s] for s in slugs], coming))
    rest = [p for s, p in BG.items() if s not in used]
    if rest:
        shelves.append(("More reading", "", rest, []))
    sid = lambda n: re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
    jump = '<p class="jump">' + " · ".join(f'<a href="#{sid(n)}">{e(n)}</a>' for n, *_ in shelves) + "</p>"
    body = "".join(f'<h3 class="shelf" id="{sid(n)}">{e(n)}</h3>{f"<p class=muted>{e(line)}</p>" if line else ""}'
                   + bg_rows(items).replace('<ul class="rows">', '<ul class="rows">' + linked_rows(coming), 1).replace("</ul>", coming_rows(coming) + "</ul>") for n, line, items, coming in shelves)
    global BG_HTML
    BG_HTML = (f'<section class="groups alt" id="background"><div class="wrap"><p class="eyebrow dark">Background</p><h2>The science behind the simulations</h2>'
               f'<p class="lede muted">ISRD simulations rest on systems science and cognitive neuroscience: feedback loops, tipping points and networks, '
               f'and how people learn and build skill. All free to read.</p>{jump}{body}</div></section>')
    page("/background/", "Background", head("Articles", "Background", "The Background articles are now a section of the Articles page.") +
         sec(f'<p>{btn("Go to Background", BG_SECTION)}</p>'), "ISRD Background articles, now on the Articles page.",
         head_extra=f'<script>location.replace("/articles/" + (location.hash || "#background"));</script>')


def build_moved():
    """The Background items used to live under /articles/<slug>/: each old address sends the reader on."""
    for slug in BG:
        to = f"/background/{slug}/"
        doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved | ISRD</title>'
               f'<meta http-equiv="refresh" content="0; url={to}"><link rel="canonical" href="https://isrd.com{to}">'
               f'<meta name="robots" content="noindex"></head><body><p>This page has moved to <a href="{to}">{to}</a>.</p></body></html>\n')
        out = ROOT / "articles" / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(doc, encoding="utf-8")


# ---- Articles: news and design notes from the studio --------------------------------------------------
def build_studio_articles():
    lead = next(a for a in ARTICLES if a["slug"] == LEAD_ARTICLE)
    cards = [card(f"{tag} · Coming soon", t, d) for tag, t, d in STUDIO_ARTICLES]
    body = (head("Articles", "From the studio",
                 "Design notes and progress from ISRD: how the titles are made, what a simulation teaches, and what we learn along the way.") +
            sec(sec_title("Start here", "The thinking behind ISRD simulations, and the articles it builds on.") +
                grid(article_cards([LEAD_ARTICLE] + lead["related"]) +
                     [card(f"{tag} · Coming soon", t, d) for tag, t, d in LEAD_COMING])) +
            sec(sec_title("Coming next", "These are being written now.") + grid(cards) +
                f'<p class="after">Looking for the science behind it all? See <a href="{BG_SECTION}"><strong>Background</strong></a> below.</p>') + BG_HTML)
    page("/articles/", "Articles", body, "Articles from ISRD, the simulation studio: design notes and progress.", section="articles")


# ---- the hero picture ---------------------------------------------------------------------------------
HERO_ART = '''<svg class="heroart" viewBox="0 0 420 340" role="img" aria-label="A ringed planet with a small shuttle in orbit">
<defs><clipPath id="ringFront"><rect x="0" y="175" width="420" height="200" transform="rotate(-14 200 175)"/></clipPath>
<radialGradient id="pl" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#3B6491"/><stop offset="1" stop-color="#16253C"/></radialGradient></defs>
<g fill="#C9D3E3"><circle cx="40" cy="40" r="1.6"/><circle cx="380" cy="60" r="1.2"/><circle cx="330" cy="300" r="1.4"/><circle cx="70" cy="280" r="1"/><circle cx="250" cy="30" r="1.2"/><circle cx="400" cy="200" r="1"/></g>
<g transform="rotate(-14 200 175)"><ellipse cx="200" cy="175" rx="170" ry="40" fill="none" stroke="#F2A541" stroke-width="3"/><ellipse cx="200" cy="175" rx="150" ry="33" fill="none" stroke="#6CC4D9" stroke-width="1.5" opacity="0.8"/></g>
<circle cx="200" cy="175" r="92" fill="url(#pl)"/>
<path d="M140 120 q60 -14 118 8" fill="none" stroke="#4E78A6" stroke-width="6" opacity="0.5" stroke-linecap="round"/><path d="M122 190 q80 18 152 -4" fill="none" stroke="#2C4A70" stroke-width="8" opacity="0.6" stroke-linecap="round"/>
<g clip-path="url(#ringFront)"><g transform="rotate(-14 200 175)"><ellipse cx="200" cy="175" rx="170" ry="40" fill="none" stroke="#F2A541" stroke-width="3"/><ellipse cx="200" cy="175" rx="150" ry="33" fill="none" stroke="#6CC4D9" stroke-width="1.5" opacity="0.8"/></g></g>
<g transform="translate(330 78) rotate(-24)"><rect x="-16" y="-7" width="32" height="14" rx="5" fill="#E8ECF2"/><rect x="-6" y="-12" width="12" height="6" rx="3" fill="#E8ECF2"/><rect x="-20" y="-3" width="5" height="6" rx="2" fill="#F2A541"/></g>
<path d="M312 88 q-40 20 -80 6" fill="none" stroke="#6CC4D9" stroke-width="1.4" stroke-dasharray="3 6"/>
</svg>'''


# ---- home ---------------------------------------------------------------------------------------------
def build_home():
    hero = (f'<div class="hero"><div class="wrap split"><div class="herotext"><p class="eyebrow">Simulation R&amp;D</p><h1>{e(HEADLINE)}</h1>'
            + "".join(f"<p>{e(p)}</p>" for p in HERO) +
            f'<div class="cta">{btn("See the simulations", "/titles/")}{btn("Start here", "/participate/", False)}</div></div>'
            f'<div class="heroartbox">{HERO_ART}</div></div></div>')
    first = sec('<div class="feature"><p class="eyebrow dark">The first simulation title</p><h2>ISRD Shuttlecraft Adventure</h2>'
                '<p class="muted">An exploration and flight simulator · Free demo opening soon</p>'
                '<p>Fly a shuttle out to a lot of fun destinations: other worlds, their peoples, and civilizations that lasted. Find out how they did it.</p>'
                f'<div class="cta">{btn("See the Shuttlecraft Adventure", SHUTTLE, False)}</div></div>')
    made = sec(sec_title("Made in the 3D Studio") + grid([
        card("Tool · in progress", "ISRD 3D Studio", "Where our games, levels and journeys are designed: worlds, creatures, ships and objects in one shared library. Opening first to people who want to build with it.", ("About the 3D Studio", "/studio/")),
        card("Coming simulation titles", "Learn, write, wonder", "A writing title where you learn the craft by writing a novel, then play it as a story. Science-learning titles. And speculative worlds just for fun.", ("See what is coming", "/titles/")),
        card("3D Studio products", "Three products, three engines", "Simple one-page simulations, 3D visualization simulations and first-person adventures, each on its own engine. All run in a web browser.", ("See the three products", "/studio/#products")),
    ]), "alt")
    who = sec(sec_title("Who it's for", "We say learning and development, and we mean it widely: anyone who wants to reach, teach or help people.") + grid([
        card("Learning and development", "Training in any field", "Workplace skills, professional training and learning products, in companies and in every field where people need to practice before it counts."),
        card("Education", "Schools and colleges", "STEAM learning, mostly at college level, where students learn a system by running it and seeing what happens."),
        card("Public purpose", "Nonprofits, agencies and think tanks", "Opinion leaders, government agencies and nonprofits who want people to see how a complex issue works, from the inside."),
        card("Any website", "Anyone with an audience", "If a 3D interactive simulation could bring your audience closer or help them in some way, it belongs here too.", ("Get in touch", "/participate/#contact")),
    ]))
    news = sec(sec_title("From the studio") + grid(article_cards([LEAD_ARTICLE]) + [card(f"Article · Coming soon", t, d) for _, t, d in LEAD_COMING]) +
               '<p class="after"><a href="/articles/"><strong>All articles</strong></a> · <a href="/articles/#background"><strong>Background articles</strong></a></p>')
    about = sec('<div class="band"><div><h2>About ISRD</h2><p>An independent studio founded by a retired software engineer, educational computing researcher and instructional designer.</p></div>'
                f'{btn("More about ISRD", "/about/", False)}</div>', "alt")
    check = sec('<div class="band"><div><h2>Will it run on your computer?</h2><p>A quick check shows which ISRD simulations are likely to run on the computer you are using now.</p></div>'
                f'{btn("Check this computer", "/check/")}</div>')
    page("/", NAME, hero + first + made + who + news + about + check, f"ISRD: {NAME}. {HEADLINE}. Titles, the 3D Studio and three simulation engines.",
         full_title=f"ISRD: {NAME}", head_extra=HASH_REDIRECT)


# ---- titles, studio, technology ------------------------------------------------------------------------
SHUTTLE = "/titles/shuttlecraft/"      # the first title's own page


def build_titles():
    body = head("Simulations", "Step into a simulation, and learn as you go",
                "Each ISRD title is a simulation you step into. What happens follows from what you do, and what you learn stays with you, not with a character.")
    body += sec('<div class="split"><div class="feature">'
                '<p class="eyebrow dark">The first simulation title · In development</p><h2>ISRD Shuttlecraft Adventure</h2>'
                '<p>An exploration and flight simulator. Fly a shuttle on loan from a very old people to a lot of fun destinations: ringed worlds, deep space, and the homes of other peoples.</p>'
                '<ul class="points"><li><strong>Every journey is new.</strong> Worlds and people are made as you meet them.</li>'
                '<li><strong>Real science.</strong> Orbits, energy, climate and life, and how a civilization lasts.</li>'
                '<li><strong>Fly it your way.</strong> One screen or four; keyboard, game controller or joystick; type to the elders or talk out loud.</li></ul>'
                '<p class="muted small">A free demo flight opens soon: orbit a planet and try to dock with a space station. The full adventure will come with a subscription. A level 3 simulation: it runs in a modern browser with WebGPU, on Windows, Mac, Linux and Chromebooks. Touch controls for phones and tablets are under development.</p>'
                f'<div class="cta">{btn("About the Shuttlecraft Adventure", SHUTTLE)}{btn("Check this computer", "/check/", False)}</div>'
                f'</div><div class="artpanel">{HERO_ART}</div></div>')
    body += sec(sec_title("Coming simulation titles", "More simulation titles join the shelf as each one is ready.") + grid([
        card("Writing", "A writing title", "Learn the writing process the way experts work, by writing a novel inside a simulation. Then turn your novel into a story you and others can play."),
        card("Science learning", "Science titles", "Orbits, energy, climate, life, and the systems that connect them."),
        card("Speculative", "Just for fun", "“What if” worlds to explore, for the joy of it."),
    ]), "alt")
    page("/titles/", "Simulations", body, "ISRD simulations: the ISRD Shuttlecraft Adventure, and the simulation titles coming next.", section="titles")


WEBGPU_NOTE = ("WebGPU lets first-person 3D software run right in a browser. The full high-fidelity picture is designed for the class of graphics cards used for video games, and we expect it to need at least 2 GB of video memory; tests on smaller machines come next. Lighter settings run on ordinary graphics too, such as a MacBook's built-in chip in Safari.")


def build_shuttlecraft():
    """The first title's own page. A stub until the game is online: open play for anyone, on a limited number of servers, with a
    waiting line. The waiting-line panel is a preview with example numbers, never live ones, until the game server reports them."""
    body = head("Simulation title · Free demo opening soon", "ISRD Shuttlecraft Adventure",
                "An exploration and flight simulator. Fly a shuttle on loan from a very old people to a lot of fun destinations: ringed worlds, "
                "deep space, and the homes of other peoples. Find out how the civilizations that lasted did it.",
                crumbs(("Simulations", "/titles/")))
    body += sec('<div class="split"><div class="feature"><h2>The free demo flight</h2>'
                '<p>Take the shuttle up, fly around a planet, and see if you can dock with a space station.</p>'
                '<h2>The full adventure</h2>'
                '<p>Subscribers fly the whole journey:</p>'
                '<ul class="points"><li><strong>Every journey is new.</strong> Worlds and people are made as you meet them.</li>'
                '<li><strong>Real science.</strong> Orbits, energy, climate and life, and how a civilization lasts.</li>'
                '<li><strong>Talk to the elders.</strong> The ship\'s guides answer your questions as you fly. Type, or talk out loud.</li>'
                '<li><strong>Fly it your way.</strong> One screen or four; keyboard, game controller or joystick.</li></ul>'
                '<p class="muted small">The subscription opens after the demo.</p></div>'
                f'<div class="artpanel">{HERO_ART}</div></div>')
    queue = ('<div class="queue" aria-label="Preview of the waiting line, with example numbers">'
             '<p class="meta">Preview · example numbers</p><h3>All shuttles are flying right now</h3>'
             '<p class="big"><strong>3</strong> people ahead of you</p>'
             '<div class="bar"><span style="width:70%"></span></div>'
             '<p class="muted small">A seat opens when a flight ends. Keep this page open, and your flight starts when your turn comes.</p>'
             '<button class="btn primary" type="button" disabled>Waiting for a seat…</button></div>')
    body += sec('<div class="split top"><div class="stack"><h2>Free demo for anyone</h2>'
                '<p>The demo flight is open to everyone, with no account and nothing to pay. It is opening soon.</p>'
                '<p>It runs on a limited number of ISRD servers, so only a set number of flights can run at once. When every shuttle is in use, '
                'you join a short waiting line. You see how many people are ahead of you, and your flight starts as soon as a seat opens.</p>'
                '<h3>What you need</h3><ul class="points"><li>A modern browser with WebGPU, such as Chrome, Edge or Safari, on any system that runs one: Windows, Mac, Linux and Chromebooks. '
                'We have run it on Windows, Mac and Linux, and other systems with the same browser support should work the same way.</li>'
                '<li>For the full high-fidelity 3D picture: an RTX-compatible graphics card with at least 2 GB of video memory.</li>'
                '<li>At lower resolution, any graphics card works. The Shuttlecraft fits its picture to the computer it is on.</li>'
                '<li>A keyboard, game controller or joystick. Touch controls for phones and tablets are under development.</li></ul>'
                f'<p class="small muted">{e(WEBGPU_NOTE)}</p>'
                f'<div class="cta">{btn("Tell me when the demo opens", "/participate/?about=other&note=Please%20tell%20me%20when%20the%20Shuttlecraft%20demo%20opens.#contact")}{btn("Check this computer", "/check/", False)}</div></div>'
                f'<div><p class="small muted">What the waiting line will look like:</p>{queue}</div></div>', "alt")
    page(SHUTTLE, "ISRD Shuttlecraft Adventure", body,
         "ISRD Shuttlecraft Adventure: an exploration and flight simulator. A free demo flight opens soon; the full adventure comes with a subscription.", section="titles")


STUDIO_MOCKUP = ('<figure class="mock"><div class="mockscreen" aria-hidden="true">'
    '<div class="mockbar"><span class="dots"><i></i><i></i><i></i></span><b>ISRD 3D Studio</b><span class="muted">Worlds · New model</span></div>'
    '<div class="mockbody"><div class="mockside"><p class="meta">Describe it</p><div class="mockinput">A ringed ice world with two small moons</div>'
    '<p class="meta">Change it</p><div class="mockinput">Make the rings brighter and thinner</div><div class="mockbtn">Make four versions</div></div>'
    '<div class="mockgrid"><div class="tile picked"><svg viewBox="0 0 120 90" aria-hidden="true"><defs><radialGradient id="mockplanet0" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#9fd3e6"/><stop offset="1" stop-color="#101a2c"/></radialGradient></defs><ellipse cx="60" cy="45" rx="50" ry="11" fill="none" stroke="#F2A541" stroke-width="2" transform="rotate(-12 60 45)"/><circle cx="60" cy="45" r="26" fill="url(#mockplanet0)"/><path d="M10 45 a50 11 0 0 0 100 0" fill="none" stroke="#F2A541" stroke-width="2" transform="rotate(-12 60 45)"/><circle cx="100" cy="18" r="3.5" fill="#C9D3E3"/><circle cx="22" cy="74" r="3.5" fill="#C9D3E3"/></svg><span>Version 1</span></div><div class="tile"><svg viewBox="0 0 120 90" aria-hidden="true"><defs><radialGradient id="mockplanet1" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#cfe6f0"/><stop offset="1" stop-color="#101a2c"/></radialGradient></defs><ellipse cx="60" cy="45" rx="50" ry="11" fill="none" stroke="#6CC4D9" stroke-width="2" transform="rotate(-12 60 45)"/><circle cx="60" cy="45" r="26" fill="url(#mockplanet1)"/><path d="M10 45 a50 11 0 0 0 100 0" fill="none" stroke="#6CC4D9" stroke-width="2" transform="rotate(-12 60 45)"/><circle cx="98" cy="20" r="3.5" fill="#C9D3E3"/></svg><span>Version 2</span></div><div class="tile"><svg viewBox="0 0 120 90" aria-hidden="true"><defs><radialGradient id="mockplanet2" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#7fb2d6"/><stop offset="1" stop-color="#101a2c"/></radialGradient></defs><ellipse cx="60" cy="45" rx="50" ry="11" fill="none" stroke="#F2A541" stroke-width="2" transform="rotate(-12 60 45)"/><circle cx="60" cy="45" r="26" fill="url(#mockplanet2)"/><path d="M10 45 a50 11 0 0 0 100 0" fill="none" stroke="#F2A541" stroke-width="2" transform="rotate(-12 60 45)"/></svg><span>Version 3</span></div><div class="tile"><svg viewBox="0 0 120 90" aria-hidden="true"><defs><radialGradient id="mockplanet3" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#b8d8e8"/><stop offset="1" stop-color="#101a2c"/></radialGradient></defs><circle cx="60" cy="45" r="26" fill="url(#mockplanet3)"/><circle cx="102" cy="22" r="3.5" fill="#C9D3E3"/><circle cx="18" cy="70" r="3.5" fill="#C9D3E3"/></svg><span>Version 4</span></div></div>'
    '<div class="mockside"><p class="meta">Settings</p>'
    + "".join(f'<div class="mockslider"><span>{n}</span><i style="--v:{v}%"></i></div>' for n, v in (("Rings", 70), ("Ice cover", 85), ("Clouds", 30), ("Moons", 40))) +
    '<div class="mockbtn amber">Approve to the library</div></div></div></div>'
    '<figcaption>A mock-up of the 3D Studio screen. The studio is under development and should be available soon.</figcaption></figure>')


LEVELS = [   # the three levels of ISRD simulation and what each needs; phone and tablet lines are predictions until tested
    ("Level 1", "Simple one-page simulations", "Any modern browser.", "Expected to run well."),
    ("Level 2", "3D visualization simulations", "A browser with WebGPU, or WebGL 2 for a lighter picture.", "Expected to run, with a lighter picture."),
    ("Level 3", "First-person adventures, such as the Shuttlecraft", "A browser with WebGPU. The full high-fidelity picture needs an RTX-compatible graphics card with at least 2 GB of video memory; lighter settings run on any graphics card.",
     "Touch controls are under development. For now, flying needs a keyboard, game controller or joystick."),
]


def levels_html(title=True):
    """The three levels as cards, for every page that lists requirements."""
    cards = "".join(f'<div class="card"><span class="meta">{e(lv)}</span><h3>{e(name)}</h3>'
                    f'<p><strong>Computers:</strong> {e(pc)}</p><p><strong>Phones and tablets:</strong> {e(mob)}</p></div>' for lv, name, pc, mob in LEVELS)
    head_ = sec_title("Three levels of simulation", "ISRD simulations come in three levels. Each needs a little more from the computer than the one before. Phone and tablet results are predictions until we test them.") if title else ""
    return head_ + f'<div class="grid">{cards}</div>'


def build_check():
    """Check this computer: check.js asks the browser what it can draw with, and lists which simulations are likely to run."""
    body = head("Check this computer", "Will it run here?",
                "Press the button and this page asks your browser what it can draw with, then predicts which of the three levels of ISRD simulation will run on this computer, phone or tablet.")
    body += sec('<div class="split top"><div class="panel"><h2>Run the check</h2><p>It takes a few seconds, and nothing is sent anywhere.</p>'
                '<div class="cta"><button class="btn primary" id="check-run" type="button">Check this computer</button></div>'
                '<div id="check-out" role="status" aria-live="polite"></div></div>'
                '<div class="stack"><h2>Checking the video memory yourself</h2>'
                '<p>Browsers don\'t report how much video memory a computer has. To see it yourself:</p>'
                '<div class="card"><h3>Windows</h3><p>Press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd> to open Task Manager, choose <strong>Performance</strong>, then <strong>GPU</strong>. '
                'Look for <strong>Dedicated GPU memory</strong>. Built-in graphics borrow main memory, so a small figure there can still run the lighter settings.</p></div>'
                '<div class="card"><h3>Mac</h3><p>Open the Apple menu and choose <strong>About This Mac</strong>. On a Mac with an Apple chip, the <strong>Memory</strong> figure is shared by the graphics, '
                'so 8 GB or more is plenty.</p></div>'
                '<div class="card"><h3>Linux</h3><p>Paste this into a terminal (it needs the mesa-utils package):</p><pre><code>glxinfo -B | grep -i memory</code></pre>'
                '<p>On an NVIDIA card, <code>nvidia-smi</code> shows the total memory too.</p></div></div></div>')
    body += sec(levels_html(), "alt")
    page("/check/", "Check this computer", body, "Check whether ISRD's simulations are likely to run on this computer.", head_extra='<script src="/check.js" defer></script>')


def build_studio():
    """The 3D Studio page: the studio's three products, one for each type of simulation, each on its own engine."""
    products = [
        ("Product 1", "Simple one-page simulations",
         "Small models that open instantly in any browser, such as Feedback Loops and the Lorenz Attractor. A first version runs the simple simulations below, and a tool for building your own is on the way.",
         "ISRD Simple Simulations Engine", "Any modern browser, on computers, phones and tablets"),
        ("Product 2", "3D visualization simulations",
         "Stocks and flows, many individuals, and changes that ripple through time, shown in 3D. A model can run forward for years in seconds, and an AI partner explains what happened.",
         "ISRD Simulation Engine", "WebGPU, with WebGL 2 for a lighter picture on phones, tablets and ordinary laptops"),
        ("Product 3", "First-person adventures",
         "First-person, high-fidelity 3D. Worlds and creatures grow from a few settings through just-in-time rendering, rather than being stored as scenery. It powers the Shuttlecraft Adventure.",
         "ISRD First-Person Simulation Engine", "WebGPU. " + WEBGPU_NOTE),
    ]
    cards = "".join(f'<div class="card"><span class="meta">{e(tag)}</span><h3>{e(name)}</h3><p>{e(text)}</p>'
                    f'<p class="small muted"><strong>Engine:</strong> {e(engine)}<br><strong>Runs on:</strong> {e(runs)}</p></div>'
                    for tag, name, text, engine, runs in products)
    steps = [("1", "Describe", "Say what you want: a ringed world, a creature, a ship, a probe."),
             ("2", "Choose", "Pick from four live versions, made in front of you."),
             ("3", "Change", "Adjust it in plain words, or click a part to change it."),
             ("4", "Approve", "It goes into the shared library, ready for the level editors.")]
    body = head("ISRD 3D Studio", "Where the titles are made",
                "The 3D Studio has three separate products, one for each type of ISRD simulation, and each runs on its own engine. All run in a web browser, so there is nothing to install. The studio is under development, and so are some of the features described here.")
    body += sec(sec_title("Our own 3D simulation engine",
                          "ISRD's proprietary 3D graphics simulation engine is built on WebGPU and WebGL, so it runs in most browsers on most platforms.") +
                STUDIO_MOCKUP)
    body += f'<section id="products" class="alt"><div class="wrap">{sec_title("Three products")}<div class="grid wide">{cards}</div></div></section>'
    body += sec(sec_title("How the 3D products work", "Describe what you want, choose from four live versions, change it in plain words, and approve it. Some of these steps are still under development.") + '<div class="grid steps">' + "".join(
        f'<div class="card"><span class="num">{n}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for n, a, b in steps) + "</div>")
    body += sec(sec_title("What they make", "What the studio is being built to make. Some of it is still under development.") + grid([
        card("Worlds", "Planets and places", "Planets with their star and rings, landscapes and towns."),
        card("Beings", "People and creatures", "Humans, other peoples and creatures, grown from their own settings."),
        card("Objects", "Ships and things", "Ships, station parts, tools, probes and buildings."),
        card("Levels", "Games and journeys", "Level editors assemble it all into games, levels and journeys."),
    ]), "alt")
    body += sec(sec_title("Just-in-time graphics", "Our approach generates 3D models in real time, in both the authoring and the rendering, using the latest graphics cards and AI.") +
                '<div class="panel"><p>Because levels are generated rather than modelled by hand, authors can build new journeys rapidly, from a reef to a civilization across time and space.</p>'
                '<p class="muted">A white paper or preprint describing the method is planned.</p></div>')
    body += sec('<div class="grid wide">'
                '<div class="panel"><h2>What you need</h2><ul class="points">'
                '<li>Any system that runs a modern browser such as Chrome, Edge or Safari: Windows, Mac, Linux, Chromebooks, tablets and phones. '
                'We have run them on Windows, Mac and Linux, and other systems with the same browser support should work the same way.</li>'
                '<li>What each level needs is listed under <a href="#levels">Three levels of simulation</a>.</li></ul>'
                f'<p>{btn("Check this computer", "/check/", False)}</p></div>'
                '<div class="panel"><h2>AI, on your own key</h2><p>The AI in ISRD\'s tools runs on your own account with an AI provider. ISRD adds nothing to the price. An ISRD plan is on the way.</p></div></div>', "alt")
    body += f'<section id="levels"><div class="wrap">{levels_html()}</div></section>'
    models = "".join(f'<a class="pill" href="/simulations/{s["id"]}/">{e(s["title"])}</a>' for s in SIMS)
    body += sec(sec_title("Try the simple simulations", f"{len(SIMS)} simple simulations run free in your browser, with no account. Soon you will be able to build your own.") +
                f'<div class="pills">{models}</div><p class="after"><a href="/simulations/"><strong>All simple simulations</strong></a></p>')
    body += sec('<div class="band dark"><div><p class="eyebrow">In progress</p><h2>Opening first to builders</h2>'
                '<p>Educators, researchers and designers who want to build with the studio are welcome to get in touch. AI runs on your own key.</p></div>'
                f'{btn("Contact ISRD", "/participate/?about=studio#contact")}</div>')
    page("/studio/", "3D Studio", body, "The ISRD 3D Studio: three products for simple, 3D visualization and first-person simulations, each on its own engine.", section="studio")


def build_technology():
    """The Technology page is now part of the 3D Studio page; its old address forwards there."""
    page("/technology/", "Technology", head("ISRD", "Technology", "The technology is now on the 3D Studio page.") +
         sec(f'<p>{btn("Go to the 3D Studio", "/studio/#products")}</p>'), "ISRD technology: now on the 3D Studio page.",
         head_extra='<script>location.replace("/studio/#products");</script>')


# ---- participate, about --------------------------------------------------------------------------------
CONTACT_JS = r"""<script>
(function () {
  var API = "__API__", KEY = "isrd-feedback-draft", NEEDS_EMAIL = ["studio", "billing"];
  var f = document.getElementById("fb"), msg = document.getElementById("fb-msg"), say = document.getElementById("fb-say"), btn = document.getElementById("fb-send");
  var hint = document.getElementById("fb-email-hint"), mark = document.getElementById("fb-email-mark");
  var q = new URLSearchParams(location.search), about = q.get("about");
  var note = q.get("note"); if (note && !msg.value) msg.value = note.slice(0, 500);
  if (about && f.topic.querySelector('option[value="' + about.replace(/[^a-z]/g, "") + '"]')) f.topic.value = about;
  var from = q.get("page") || (document.referrer.indexOf(location.origin) === 0 ? document.referrer.slice(location.origin.length) : "");
  try { var d = JSON.parse(localStorage.getItem(KEY) || "null"); if (d && d.message && !note) { msg.value = d.message; f.name.value = d.name || ""; f.email.value = d.email || ""; } } catch (e) {}
  var needsEmail = function () { return NEEDS_EMAIL.indexOf(f.topic.value) >= 0; };
  var showEmail = function () {          // an email is needed for the studios and for subscriptions; for the rest it is the person's choice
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


def contact_form():
    # The topic values are the ones the studio server's inbox already knows; only their labels changed.
    topics = (("studio", "Shuttlecraft access or a studio"), ("website", "The website"), ("article", "An article"),
              ("library", "The library"), ("billing", "Writing Studio subscriptions"), ("other", "Something else"))
    return ('<div class="formpanel" id="contact"><h2>Contact ISRD</h2><form id="fb" class="form" novalidate>'
            '<label>About<select name="topic">' + "".join(f'<option value="{k}">{e(v)}</option>' for k, v in topics) + '</select></label>'
            '<label>Your name<input name="name" type="text" maxlength="80" autocomplete="name" required></label>'
            '<label><span>Email <span id="fb-email-mark" hidden>(needed to answer you)</span></span><input name="email" type="email" maxlength="200" autocomplete="email">'
            '<span class="small" id="fb-email-hint" '
            f'data-need="We answer from {e(SUPPORT_EMAIL)} about access, the studios and subscriptions." '
            f'data-choice="Leave it empty for a general response, or add it for a personal answer from {e(SUPPORT_EMAIL)}."></span></label>'
            '<label>What would you like to make, learn or test?<textarea id="fb-msg" name="message" rows="6" maxlength="5000" required></textarea></label>'
            '<label class="trap" aria-hidden="true">Website<input name="website" type="text" tabindex="-1" autocomplete="off"></label>'
            '<div class="cta"><button class="btn primary" id="fb-send" type="submit">Send</button></div>'
            '<p id="fb-say" role="status" aria-live="polite"></p></form>'
            '<div id="fb-done" hidden><h3>Thank you!</h3><p>Your note is on its way, and a person reads every one.</p>'
            '<div class="cta"><a class="btn primary" href="/">ISRD home</a><a class="btn ghost" href="/participate/#contact">Send another note</a></div></div></div>'
            + CONTACT_JS.replace("__API__", FEEDBACK_API))


def build_participate():
    body = head("Participate", "Get in touch",
                "ISRD is a small studio, and today the way in is to get in touch. Tell us what you would like to make, learn or test, and we will reply by email. More ways to take part are on the way.")
    body += sec('<div class="split top"><div class="stack"><h2>Start here</h2>'
                '<div class="card"><h3>Want to fly the Shuttlecraft Adventure?</h3><p>A free demo flight opens soon: orbit a planet and dock with a space station. '
                f'<a href="{SHUTTLE}">See what to expect</a>.</p></div>'
                '<div class="card"><h3>Curious?</h3><p>Read about the <a href="/titles/">Shuttlecraft Adventure</a>, then try one of the <a href="/simulations/">simple simulations</a>.</p></div>'
                '<div class="card"><h3>Educator, researcher or designer?</h3><p>Read about the <a href="/studio/">3D Studio</a> and its <a href="/studio/#products">three products</a>, then write to us about what you would like to build.</p></div>'
                '<div class="card"><h3>A nonprofit, agency, think tank or company?</h3><p>If a 3D interactive simulation could help your audience, or fit into your training, tell us what you have in mind.</p></div>'
                f'</div>{contact_form()}</div>')
    body += sec(sec_title("Coming soon") + grid([
        card("Tool", "The studio opens", "The 3D Studio opens to its first builders."),
        card("News", "A newsletter", "Notes from the studio."),
    ]), "alt")
    page("/participate/", "Participate", body, "How to take part in ISRD today: get in touch, ask for Shuttlecraft access, or build with the studio.", section="participate")
    moved = '<script>location.replace("/participate/" + location.search + "#contact");</script>'
    for old in ("/contact/", "/feedback/"):       # old links (the studio's sign-in screen, older pages) still arrive here
        page(old, "Contact", head("ISRD", "Contact", "The contact form is on the Participate page.") +
             sec(f'<p>{btn("Go to the contact form", "/participate/#contact")}</p>'), "Contact ISRD", head_extra=moved)


def build_about():
    commitments = [("See the whole.", "Show how the parts connect and where a change travels."),
                   ("Design for the learner.", "Use their words, and fit the challenge to where they are."),
                   ("Test it.", "Run the model, report what happened, and say how sure we are."),
                   ("Keep people in charge.", "The AI proposes; the person decides.")]
    body = head("About", "About ISRD", f"ISRD ({NAME}) is an independent studio that makes simulations for learning how whole systems work, and the tools to build them.")
    body += sec('<div class="split top"><div class="prose">'
                '<p>It was founded by Kurt Rowley, PhD, a retired software engineer, educational computing researcher and instructional designer, and it draws on decades of work in learning with technology, systems science and cognitive science.</p>'
                '<p><strong>What makes it different:</strong> ISRD focuses on engaging, and sometimes gamified, interactive simulations. In most simulation games, the character gains the skill. Here, the player does.</p>'
                '<p>ISRD is Kurt Rowley\'s own research practice, a new and separate business. Its initials come from Instructional Systems Research and Development, an earlier company Kurt was part of, and the work follows on from his research there. '
                'The science behind it is in the <a href="/articles/#background">Background</a> articles.</p>'
                '</div>'
                '<div class="stack"><h2>Four commitments</h2>' + "".join(
                    f'<div class="card row"><span class="num">{i}</span><p><strong>{e(h)}</strong> {e(d)}</p></div>' for i, (h, d) in enumerate(commitments, 1)) +
                '</div></div>')
    body += sec('<p class="lede">For the story of the person behind ISRD, read Kurt Rowley’s article '
                '<a href="/background/the-long-way-to-simulation/"><strong>The long way to simulation</strong></a>.</p>', "alt")
    page("/about/", "About", body, f"About ISRD, {NAME}.", section="about")


# ---- ISRD Library (an older page, kept for its links) ---------------------------------------------------
def build_press():
    body = head("ISRD Library", "Free books by writers who are learning",
                "The ISRD Library, published by ISRD Press, shares the work of people who write with the ISRD Writing Studio. Every work is free to read.") + prose(
        f'<div class="cta"><a class="btn primary" href="{LIBRARY_URL}">Open the ISRD Library →</a></div>'
        "<h2>Read</h2>"
        "<p>Browse stories and books by genre, check one out, and read it online. Some are complete, and some are shared in parts while the author is still writing.</p>"
        "<h2>Help an author improve</h2>"
        "<p>Readers who join a beta leave comments that help the author revise. Authors read every comment.</p>"
        "<h2>How each work was made</h2>"
        "<p>Each work states how it was written, from written by the author with coaching, through shared writing, to drafted by AI and revised by the author.</p>"
        f'<p>The library is open at <a href="{LIBRARY_URL}">library.isrd.com</a>. Writers begin in the <a href="{WRITER_URL}">ISRD Writing Studio</a>.</p>')
    page("/press/", "ISRD Library", body, "The ISRD Library: stories and books written with the ISRD Writing Studio, free to read.")


# ---- software (older landing pages, kept for their links) ------------------------------------------------
def soft_href(s):
    return f'/software/{s["id"]}/'


def contact_line():
    return 'For information about software or access to the beta, <a href="/participate/#contact">send us a note</a>.'


def writer_cta():
    """Start a trial, Subscribe, Sign in. Trials and subscriptions are arranged through the contact form until they can be bought here."""
    return ('<div class="cta">'
            '<a class="btn primary" href="/participate/?about=studio&amp;note=I%20would%20like%20a%20trial%20of%20the%20Writing%20Studio.#contact">Start a trial</a>'
            '<a class="btn ghost" href="/participate/?about=billing&amp;note=I%20would%20like%20to%20subscribe%20to%20the%20Writing%20Studio.#contact">Subscribe</a>'
            f'<a class="btn ghost" href="{WRITER_SIGN_IN}">Sign in</a></div>'
            '<p class="muted">Trials and subscriptions are arranged personally for now: send the note, and we set up your account and reply.</p>')


def build_software():
    crumb = crumbs(("Home", "/"))
    for s in SOFTWARE:
        host = s["url"].split("//", 1)[-1].rstrip("/")
        body, m = render(f"software/{s['file']}")
        top = ""
        if s["id"] == "writer":
            top = writer_cta()
            access = writer_cta() + f'<p class="muted">Already a member? <a href="{WRITER_SIGN_IN}">Sign in to the Writing Studio</a>.</p>'
        elif s.get("live"):
            access = f'<p><a class="btn primary" href="{s["url"]}">Open {e(s["title"])} →</a></p><p class="muted">{contact_line()}</p>'
        else:
            access = f'<p>It will open at {e(host)} soon.</p><p class="muted">{contact_line()}</p>'
        video = (f'<div class="video"><iframe src="{e(s["video"])}" title="{e(s["title"])}: a short tour" loading="lazy" allowfullscreen></iframe></div>'
                 if s.get("video") else "")
        page(soft_href(s), s["title"], head("More from ISRD · " + host, s["title"], s.get("tagline", ""), crumb) +
             prose(top + video + body + f'<h2>Get started</h2>{access}'), s["description"], m)
    page("/software/", "More from ISRD", head("ISRD", "More from ISRD", "Other studios and apps from ISRD, each on its own site.") +
         sec(grid([card(s["url"].split("//", 1)[-1].rstrip("/"), s["title"], s["description"], ("About it", soft_href(s))) for s in SOFTWARE]) +
             f'<p class="after">See everything on the <a href="{STUDIOS_URL}">All studios</a> page.</p>'),
         "More from ISRD: the Writing Studio and other apps.")


# ---- simple simulations --------------------------------------------------------------------------------
ERA = {3: "Era 3: Complexity and chaos", 4: "Era 4: Networked complexity", 5: "Era 5: Entanglement"}
NATIVE = {"boids", "feedback", "lorenz", "era4-network", "era5-entanglement"}


def build_simulations():
    cards = "".join(f'<a class="card" href="/simulations/{s["id"]}/"><span class="meta">{e(s["concept"])}</span><h3>{e(s["title"])}</h3>'
                    f'<p>{e(s["description"])}</p><span class="go">Run it →</span></a>' for s in SIMS)
    page("/simulations/", "Simple simulations", head("Simple simulations", "Systems you can run",
         "Small models of feedback, emergence, chaos and network spread that open instantly in your browser. Change a setting and watch the system respond. "
         "They run on the ISRD Simple Simulations Engine.") + sec(f'<div class="grid">{cards}</div>'),
         "Simple simulations from ISRD: feedback, emergence, chaos and networks, free in your browser.", section="studio")


def build_sim_pages():
    for s in SIMS:
        assert s["id"] in NATIVE, f"no simulation module for {s['id']!r} (simulations/js/runner.js)"
        meta = f'{ERA.get(s["era"], "")} · {s["concept"]}'
        stage = ('<section><div class="wrap"><div id="sim-app" data-sim="%s"><p class="muted">Loading the simulation…</p></div>'
                 '<noscript><p>This simulation needs JavaScript.</p></noscript>'
                 '<div class="prose simnote"><h2>About this model</h2><p>%s</p></div></div></section>'
                 '<script type="module" src="/simulations/js/runner.js"></script>') % (s["id"], e(s["description"]))
        page(f"/simulations/{s['id']}/", s["title"], head("Simple simulation · " + meta, s["title"], "", crumbs(("Simple simulations", "/simulations/"))) + stage,
             s["description"][:200], section="studio")


def build_404():
    body = (head("Not found", "That page has moved or does not exist", "Try one of these.") +
            sec(f'<div class="cta">{btn("Home", "/")}{btn("Simulations", "/titles/", False)}{btn("Articles", "/articles/", False)}</div>'))
    page("/__404__/", "Page not found", body, "Page not found", head_extra=REDIRECT)
    out = ROOT / "__404__" / "index.html"
    (ROOT / "404.html").write_text(out.read_text(encoding="utf-8"), encoding="utf-8")
    shutil.rmtree(ROOT / "__404__")


# The page a Cloudflare Worker sends visitors to when the studio's server (at home) cannot be reached.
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


def build_offline():
    body = (head("Back soon", "The server is offline for a moment",
                 "ISRD's studios run on ISRD's own server, which is restarting or being updated. "
                 "Your work is saved on it and will be there when it returns.") +
            '<section><div class="wrap"><p id="offline-status" class="muted" role="status" aria-live="polite">Checking…</p>'
            '<div class="cta"><a class="btn primary" id="offline-back" href="/" style="display:none">Try again now</a>'
            '<a class="btn ghost" href="/">ISRD home</a></div>'
            '</div></section>' + OFFLINE_JS)
    page("/offline/", "Back soon", body, "The ISRD server is offline for a moment", head_extra=OFFLINE_HEAD)


if __name__ == "__main__":
    for d in ("articles", "background"):
        shutil.rmtree(ROOT / d, ignore_errors=True)      # so a removed item does not leave its page behind
    for fn in (build_articles, build_reports, build_programs, build_readings, build_media, build_background, build_moved,
               build_studio_articles, build_home, build_titles, build_shuttlecraft, build_check, build_studio, build_technology, build_participate, build_about,
               build_press, build_software, build_simulations, build_sim_pages, build_404, build_offline):
        fn()
    print(f"built {len(BG)} Background items, {len(SIMS)} simple simulations")
