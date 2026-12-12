"""Build the Christian Party of America redesign: content/*.html + assets/ -> docs/ (the folder GitHub Pages serves).

Run:  python build.py
No third-party packages needed.
"""
import hashlib, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "docs")
OFFICIAL = "https://christianpartyofamerica.com/"
PDF_BASE = "https://img1.wsimg.com/blobby/go/49682cf5-ef78-478e-823c-51d27aacc1fd/"
PDFS = {
    "platform": PDF_BASE + "The_2016_Platform_of_the_Christian_Party_of_Am.pdf",
    "objections": PDF_BASE + "Christian%20Party%20of%20America%20Responses%20to%20Object.pdf",
    "membership": PDF_BASE + "CHRISTIAN%20PARTY%20OF%20AMERICA%20MEMBERSHIP%20-99877e4.pdf",
}

# slug, page title, nav label, group, kind, one-line summary (used in menus, previews and meta description)
PAGES = [
    ("index", "Christian Party of America", "Home", "start", "Home",
     "A national party of Christian constitutionalists, founded in 2010. Twelve principles, one platform."),
    ("our-platform", "The Platform", "Platform", "believe", "Founding document",
     "The full platform ratified April 23, 2016: thirteen planks from the sanctity of life to character in public service."),
    ("biblical-world-view", "A Biblical World View", "Biblical World View", "believe", "Essay",
     "National Chairman Clell Drumheller on worldview, and three questions for every Christian."),
    ("constitutional-heritage", "Our Constitutional Heritage", "Constitutional Heritage", "believe", "Source quotes",
     "The Founders in their own words: Washington, Jay, Story, Adams, Witherspoon and Morse on faith and the Republic."),
    ("responses-to-objections", "Responses to Objections", "Responses to Objections", "believe", "Field guide",
     "Fifteen objections members hear when recruiting, each with the party's answer."),
    ("opposing-globalism-1", "Christians Opposing Globalism", "Opposing Globalism", "act", "Initiative",
     "What the party means by globalism, why it wants to end the Federal Reserve, and its six-point strategy."),
    ("freedom-shield-program", "The Freedom Shield Program", "Freedom Shield", "act", "Program",
     "A network of local groups, as small as two or three people, meeting for fellowship, study and community action."),
    ("survival-tactics", "Survival Tactics", "Survival Tactics", "act", "Resource list",
     "Freedom Shield's preparedness resources: water, food, gardening, power and communication."),
    ("international-relations", "International Relations Committee", "International Relations", "act", "Committee",
     "How the party offers fellowship and information to believers abroad who reach out."),
    ("monthly-conference-call", "Monthly Conference Call", "Conference Call", "join", "Event",
     "Second Thursday of every month, 8:30 PM Eastern. Open to the public. Call 551-241-6870."),
    ("cpa-full-member-pledge", "The Full Member Pledge", "Full Member Pledge", "join", "Founding document",
     "The statement of faith every Full Member affirms, and the rights that membership carries."),
    ("volunteer-membership-form", "Volunteer Membership", "Membership Form", "join", "Application",
     "Four steps to join as a volunteer: read the principles, read the pledge, print the form, mail it in."),
    ("candidate-endorsement", "Candidate Endorsement", "Candidate Endorsement", "join", "Standard",
     "The steps to nominate a candidate and the Gold Standard system the party uses to vet and rate them."),
    ("contact-us", "Contact Us", "Contact", "join", "Contact",
     "Mailing address, fax and the National Chairman's email."),
]
GROUPS = [
    ("believe", "Believe", "What the party holds, in its own documents."),
    ("act", "Act", "Initiatives and programs under way."),
    ("join", "Join", "Meet the party and become a member."),
]
STAGES = [("start", "Start"), ("believe", "Believe"), ("act", "Act"), ("join", "Join")]

# Related documents shown at the foot of each page (cross-links with previews).
RELATED = {
    "our-platform": ["index.html#principles", "cpa-full-member-pledge.html", "constitutional-heritage.html", "responses-to-objections.html"],
    "biblical-world-view": ["cpa-full-member-pledge.html", "our-platform.html#liberty", "responses-to-objections.html#objection-11"],
    "constitutional-heritage": ["our-platform.html#preamble", "responses-to-objections.html#objection-12", "biblical-world-view.html"],
    "responses-to-objections": ["our-platform.html", "candidate-endorsement.html", "volunteer-membership-form.html"],
    "opposing-globalism-1": ["freedom-shield-program.html", "survival-tactics.html", "our-platform.html#economy", "our-platform.html#national-sovereignty"],
    "freedom-shield-program": ["opposing-globalism-1.html", "survival-tactics.html", "monthly-conference-call.html", "cpa-full-member-pledge.html"],
    "survival-tactics": ["freedom-shield-program.html", "opposing-globalism-1.html", "monthly-conference-call.html"],
    "international-relations": ["monthly-conference-call.html", "our-platform.html#national-sovereignty", "contact-us.html"],
    "monthly-conference-call": ["freedom-shield-program.html", "volunteer-membership-form.html", "contact-us.html"],
    "cpa-full-member-pledge": ["volunteer-membership-form.html", "index.html#principles", "our-platform.html", "candidate-endorsement.html"],
    "volunteer-membership-form": ["cpa-full-member-pledge.html", "index.html#principles", "monthly-conference-call.html"],
    "candidate-endorsement": ["cpa-full-member-pledge.html", "our-platform.html#character", "index.html#principles"],
    "contact-us": ["monthly-conference-call.html", "volunteer-membership-form.html"],
}

# Phrases that become links to the document they name. First match per section, never to the page itself.
AUTOLINKS = [
    (r"Full Member(?:ship)? [Pp]ledge", "cpa-full-member-pledge.html"),
    (r"“?Christians Opposing Globalism”?", "opposing-globalism-1.html"),
    (r"Freedom Shield", "freedom-shield-program.html"),
    (r"Gold Standard System|vetted for candidacy", "candidate-endorsement.html"),
    (r"“?CPA Principles”?|Principles of the Christian Party of America|“Principles”", "index.html#principles"),
    (r"Federal Reserve System|Federal Reserve", "our-platform.html#economy"),
    (r"\b[Pp]latform\b", "our-platform.html"),
    (r"[Cc]onference calls?", "monthly-conference-call.html"),
    (r"[Ss]urvival strategies", "survival-tactics.html"),
    (r"Founding Fathers|Founding Generation|Nation[’']s Founders", "constitutional-heritage.html"),
    (r"Biblical worldview|Worldview issues", "biblical-world-view.html"),
    (r"join the Christian Party of America|join the team today", "volunteer-membership-form.html"),
]

# Hover / focus / tap definitions. First match per page.
TERMS = [
    (r"[Jj]ury nullification", "A jury's power to acquit when it judges the law itself, or its use in the case, to be unjust."),
    (r"(?<![Jj]ury )\b[Nn]ullification", "The doctrine that a state may treat a federal act it judges unconstitutional as void within its borders."),
    (r"\b[Ii]nterposition", "A state placing itself between its citizens and a federal act it considers unconstitutional."),
    (r"“?[Ss]trict [Cc]onstruction”?", "Reading the Constitution's words narrowly: government holds only the powers the text plainly grants."),
    (r"“?[Oo]riginal [Ii]ntent(?!s)”?", "Interpreting the Constitution by what its framers and ratifiers meant when it was adopted."),
    (r"Sixteenth Amendment", "Ratified 1913. Lets Congress tax incomes without dividing the tax among the states by population."),
    (r"Seventeenth Amendments?", "Ratified 1913. Moved the election of U.S. senators from state legislatures to a direct popular vote."),
    (r"Posse comitatus", "The Posse Comitatus Act of 1878 limits the use of federal troops for civilian law enforcement."),
    (r"“?enumerated powers”?", "The specific powers the Constitution lists for Congress, chiefly in Article I, Section 8."),
    (r"\bFISA\b", "The Foreign Intelligence Surveillance Act of 1978, which created a special court to approve surveillance warrants."),
    (r"\bfiat money", "Currency not backed by a commodity such as gold. Its value rests on government decree."),
    (r"“?weltanschauung”?", "German for worldview: the lens through which a person interprets all of reality."),
    (r"“?Lex Rex”?", "Latin for \"the law is king.\" Also the title of Samuel Rutherford's 1644 treatise."),
    (r"“?due process”?", "The guarantee that government follow fair legal procedures before depriving anyone of life, liberty or property."),
    (r"\bHome Rule\b|\bhome rule\b", "Local self-government: decisions made by the community they affect."),
    (r"Full Members?\b", "The party's voting membership, roughly equivalent to a committeeman or committeewoman in other parties."),
]

NO_TOUCH = {"a", "h1", "h2", "h3", "h4", "summary", "button", "label", "script", "style", "footer", "figcaption", "input", "textarea", "address"}
TEXT_HOSTS = {"p", "li"}
VOID = {"br", "img", "input", "hr", "meta", "link", "source"}

ICON = {
    "chev": '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "arrow": '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "back": '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M13 8H3M7 4L3 8l4 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "theme": '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8 2.5a5.5 5.5 0 010 11z" fill="currentColor"/></svg>',
    "menu": '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 5h11M2.5 11h11" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    "close": '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    "ext": '<svg class="i i-ext" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3H3v10h10v-3M9 3h4v4M13 3L7.5 8.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

BY = {p[0]: p for p in PAGES}
VER = "0"  # set in build() from the file contents, so browsers refetch assets when they change


def esc(s):
    return html.escape(s, quote=True)


def href(slug):
    return slug + ".html"


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def transform(body, slug):
    """Auto-link named documents and wrap glossary terms, touching only text inside <p>/<li>."""
    tokens = re.split(r"(<[^>]+>)", body)
    stack, out = [], []
    used_links, used_terms = set(), set()
    for tok in tokens:
        if tok.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", tok)
            if m:
                closing, name = m.group(1), m.group(2).lower()
                if closing:
                    if name in stack:
                        while stack and stack.pop() != name:
                            pass
                elif name not in VOID and not tok.endswith("/>"):
                    stack.append(name)
                    if name == "section" or (name == "details" and 'class="qa' in tok):
                        used_links = set()
            out.append(tok)
            continue
        if not tok.strip() or not (set(stack) & TEXT_HOSTS) or (set(stack) & NO_TOUCH):
            out.append(tok)
            continue
        segs = [(tok, False)]

        def apply(pattern, make, key, used):
            nonlocal segs
            if key in used:
                return
            new = []
            done = False
            for text, locked in segs:
                if locked or done:
                    new.append((text, locked)); continue
                m = re.search(pattern, text)
                if not m:
                    new.append((text, locked)); continue
                new.append((text[:m.start()], False))
                new.append((make(m.group(0)), True))
                new.append((text[m.end():], False))
                done = True
            segs = new
            if done:
                used.add(key)

        for pattern, target in AUTOLINKS:
            if target.split("#")[0] == href(slug):
                continue
            apply(pattern, lambda t, target=target: '<a href="%s">%s</a>' % (target, t), target, used_links)
        for pattern, tip in TERMS:
            apply(pattern, lambda t, tip=tip: '<span class="term" tabindex="0" role="button" aria-description="%s" data-tip="%s">%s</span>' % (esc(tip), esc(tip), t), pattern, used_terms)
        out.append("".join(t for t, _ in segs))
    return "".join(out)


def sections_of(body):
    """(id, heading text, excerpt) for each <section id> / <details id> that carries a heading."""
    found = []
    for m in re.finditer(r'<section[^>]*\bid="([^"]+)"[^>]*>\s*<h2[^>]*>(.*?)</h2>(.*?)</section>', body, re.S):
        text = strip_tags(m.group(3))
        found.append((m.group(1), strip_tags(m.group(2)), text[:190].rsplit(" ", 1)[0] + ("..." if len(text) > 190 else "")))
    return found


def qa_of(body):
    found = []
    for m in re.finditer(r'<details class="qa[^"]*" id="([^"]+)">.*?<span class="qa-q">(.*?)</span>.*?<div class="qa-a">(.*?)</div>', body, re.S):
        text = strip_tags(m.group(3))
        found.append((m.group(1), "Objection: " + strip_tags(m.group(2)), text[:190].rsplit(" ", 1)[0] + "..."))
    return found


def nav_html(slug):
    parts = []
    for gid, label, blurb in GROUPS:
        items = "".join(
            '<li><a href="%s"%s><span class="menu-t">%s</span><span class="menu-d">%s</span></a></li>'
            % (href(p[0]), ' aria-current="page"' if p[0] == slug else "", esc(p[2]), esc(p[5]))
            for p in PAGES if p[3] == gid)
        active = " is-here" if BY[slug][3] == gid else ""
        parts.append(
            '<div class="nav-group%s"><button class="nav-btn" type="button" aria-expanded="false" aria-controls="menu-%s">%s%s</button>'
            '<div class="menu" id="menu-%s"><p class="menu-blurb">%s</p><ul>%s</ul></div></div>'
            % (active, gid, label, ICON["chev"], gid, esc(blurb), items))
    return "".join(parts)


def route_list_html(slug):
    rows = []
    for sid, slabel in STAGES:
        items = "".join(
            '<li><a href="%s" data-route="%s"%s><span class="tick" aria-hidden="true"></span>%s</a></li>'
            % (href(p[0]), p[0], ' aria-current="page"' if p[0] == slug else "", esc(p[2]))
            for p in PAGES if p[3] == sid)
        rows.append('<div class="route-stage"><p>%s</p><ol>%s</ol></div>' % (slabel, items))
    return "".join(rows)


def head_html(slug, title, desc):
    full = ("%s (redesign concept)" % title) if slug == "index" else "%s | Christian Party of America (redesign concept)" % title
    return """<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="robots" content="noindex">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<meta name="theme-color" content="#12294b">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<script>(function(){var d=document.documentElement;d.className='js';setTimeout(function(){if(!window.CPA_READY)d.className=''},3000);try{var t=localStorage.getItem('cpa-theme');if(t)d.dataset.theme=t}catch(e){}})()</script>
<link rel="stylesheet" href="assets/site.css?v=%s">
<script src="assets/pages.js?v=%s" defer></script>
<script src="assets/site.js?v=%s" defer></script>
</head>
""" % (esc(full), esc(desc), esc(full), esc(desc), VER, VER, VER)


def chrome_top(slug):
    return """<body data-page="%s">
<a class="skip" href="#main">Skip to content</a>
<div class="concept-bar" role="note">Redesign concept, not the official site. The official site is <a href="%s" rel="noopener">christianpartyofamerica.com</a>.</div>
<header class="site-head" id="top">
  <div class="wrap head-row">
    <a class="brand" href="index.html" aria-label="Christian Party of America, home">
      <img src="assets/img/shield.jpg" alt="" width="44" height="41">
      <span class="brand-name">Christian Party <span>of America</span></span>
    </a>
    <nav class="nav" aria-label="Main" id="site-nav">%s</nav>
    <div class="head-tools">
      <button class="route-btn" type="button" aria-expanded="false" aria-controls="route-panel" data-tip-static="Your route: pages you have opened, saved only in this browser">
        <svg class="ring" viewBox="0 0 36 36" aria-hidden="true"><circle class="ring-bg" cx="18" cy="18" r="15"/><circle class="ring-fg" cx="18" cy="18" r="15" pathLength="100"/></svg>
        <span class="route-count" aria-hidden="true">0/14</span><span class="sr">Your route: pages opened</span>
      </button>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="Switch between light and dark" data-tip-static="Light or dark">%s</button>
      <a class="btn btn-primary head-cta" href="volunteer-membership-form.html">Become a member</a>
      <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><span class="when-closed">%s</span><span class="when-open">%s</span></button>
    </div>
  </div>
  <div class="route-panel" id="route-panel" hidden>
    <div class="wrap">
      <div class="route-panel-head"><p class="route-title">Your route through the site</p><p class="route-status" aria-live="polite"></p><button type="button" class="btn btn-quiet" data-route-reset>Reset progress</button></div>
      <p class="route-note">A tick marks a page you have opened. Progress is saved only in this browser.</p>
      <div class="route-stages">%s</div>
    </div>
  </div>
  <div class="progress" aria-hidden="true"><span></span></div>
</header>
""" % (slug, OFFICIAL, nav_html(slug), ICON["theme"], ICON["menu"], ICON["close"], route_list_html(slug))


def footer_html():
    cols = []
    for gid, label, _ in GROUPS:
        links = "".join('<li><a href="%s">%s</a></li>' % (href(p[0]), esc(p[2])) for p in PAGES if p[3] == gid)
        cols.append('<div><p class="foot-h">%s</p><ul>%s</ul></div>' % (label, links))
    return """<footer class="site-foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <img src="assets/img/shield.jpg" alt="Christian Party of America shield" width="96" height="90" loading="lazy">
      <p class="foot-motto">One Nation Under God</p>
      <address>Christian Party of America<br>P.O. Box 3334<br>Chapel Hill, NC 27515</address>
    </div>
    %s
  </div>
  <div class="wrap foot-base">
    <p>Text and logo belong to the Christian Party of America. This is an unofficial redesign concept. <a href="%s" rel="noopener">Visit the official site</a>.</p>
    <button type="button" class="btn btn-quiet foot-motion" data-motion-toggle aria-pressed="false">Pause motion</button>
    <a class="to-top" href="#top">Back to top</a>
  </div>
</footer>
<div class="pop" id="pop" role="tooltip" hidden></div>
</body>
</html>
""" % ("".join(cols), OFFICIAL)


def related_html(slug, meta):
    items = RELATED.get(slug)
    if not items:
        return ""
    lis = []
    for target in items:
        info = meta["anchors"].get(target) or meta["pages"].get(target.split("#")[0][:-5])
        page = meta["pages"][target.split("#")[0][:-5]]
        title = info["t"]
        lis.append('<li class="reveal"><a class="doc-row" href="%s"><span class="doc-kind">%s</span><span class="doc-title">%s</span><span class="doc-go">%s</span></a></li>'
                   % (target, esc(page["k"]), esc(title), ICON["arrow"]))
    return '<section class="related" aria-labelledby="related-h"><h2 id="related-h">Related documents</h2><ul class="doc-list">%s</ul></section>' % "".join(lis)


def route_foot_html(slug):
    order = [p[0] for p in PAGES]
    i = order.index(slug)
    stage = BY[slug][3]
    ids = [s for s, _ in STAGES]
    si = ids.index(stage) if stage in ids else -1
    steps = "".join(
        '<li class="%s"%s><span>%s%s</span></li>' % (
            "is-here" if sid == stage else ("is-done" if ids.index(sid) < si else ""),
            ' aria-current="step"' if sid == stage else "",
            label, '<span class="sr"> (done)</span>' if ids.index(sid) < si else "")
        for sid, label in STAGES)
    prev_card = next_card = ""
    if i > 0:
        p = BY[order[i - 1]]
        prev_card = '<a class="step-card step-prev" href="%s"><span class="step-dir">%s Previous</span><span class="step-t">%s</span></a>' % (href(p[0]), ICON["back"], esc(p[2]))
    if i < len(order) - 1:
        p = BY[order[i + 1]]
        next_card = '<a class="step-card step-next" href="%s"><span class="step-dir">%s %s</span><span class="step-t">%s</span><span class="step-d">%s</span></a>' % (href(p[0]), "Start the route" if i == 0 else "Next on the route", ICON["arrow"], esc(p[2]), esc(p[5]))
    else:
        next_card = '<a class="step-card step-next" href="index.html"><span class="step-dir">End of the route %s</span><span class="step-t">Back to the start</span><span class="step-d">You have reached the last page. Open your route in the header to see what you have read.</span></a>'  % ICON["arrow"]
    return """<nav class="route-foot" aria-label="Route through the site">
  <div class="wrap">
    <ol class="stepper">%s</ol>
    <p class="route-pos">Page %d of %d</p>
    <div class="step-cards">%s%s</div>
  </div>
</nav>
""" % (steps, i + 1, len(order), prev_card, next_card)


def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))

    global VER
    blobs = [open(os.path.join(ROOT, "assets", n), "rb").read() for n in ("site.css", "site.js")]
    blobs.append(open(os.path.abspath(__file__), "rb").read())
    blobs += [open(os.path.join(SRC, n), "rb").read() for n in sorted(os.listdir(SRC))]
    VER = hashlib.md5(b"".join(blobs)).hexdigest()[:8]

    bodies, meta = {}, {"pages": {}, "anchors": {}, "route": [p[0] for p in PAGES], "pdfs": PDFS}
    for slug, title, nav, group, kind, summary in PAGES:
        raw = open(os.path.join(SRC, slug + ".html"), encoding="utf-8").read()
        for key, url in PDFS.items():
            raw = raw.replace("{{pdf:%s}}" % key, url)
        raw = raw.replace("{{official}}", OFFICIAL)
        raw = re.sub(r'<ol class="points" start="(\d+)">', r'<ol class="points" start="\1" style="--start:\1">', raw)
        for name, svg in ICON.items():
            raw = raw.replace("{{i:%s}}" % name, svg)
        bodies[slug] = raw
        words = len(strip_tags(raw).split())
        meta["pages"][slug] = {"t": title if slug != "index" else "Home", "n": nav, "k": kind, "s": summary, "m": max(1, round(words / 220)), "g": group}
        for sid, heading, excerpt in sections_of(raw) + qa_of(raw):
            meta["anchors"]["%s#%s" % (href(slug), sid)] = {"t": heading, "s": excerpt}
    meta["anchors"]["index.html#principles"] = {"t": "The Twelve Principles", "s": "Pro-life, pro-liberty and pro-property; national sovereignty; the rule of law; limited constitutional government; sound money; good character in office."}

    with open(os.path.join(OUT, "assets", "pages.js"), "w", encoding="utf-8") as f:
        f.write("window.CPA=" + json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + ";\n")

    for slug, title, nav, group, kind, summary in PAGES:
        body = transform(bodies[slug], slug)
        page = [head_html(slug, title, summary), chrome_top(slug)]
        if slug == "index":
            page.append('<main id="main" class="home">%s%s</main>\n' % (body, route_foot_html(slug)))
        else:
            lede = ""
            m = re.match(r"\s*<!--lede:(.*?)-->", body, re.S)
            if m:
                lede = m.group(1).strip(); body = body[m.end():]
            secs = sections_of(bodies[slug])
            toc = ""
            if len(secs) >= 3:
                lis = "".join('<li><a href="#%s">%s</a></li>' % (sid, esc(h)) for sid, h, _ in secs)
                toc = ('<aside class="rail"><details class="toc" open><summary>On this page</summary><ol>%s</ol></details></aside>' % lis)
            gl = dict((g[0], g[1]) for g in GROUPS)[group]
            page.append("""<main id="main">
<header class="page-head">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="index.html">Home</a></li><li><span>%s</span></li><li aria-current="page">%s</li></ol></nav>
    <p class="kind">%s</p>
    <h1>%s</h1>
    <p class="lede">%s</p>
    <p class="page-meta"><span>%d min read</span>%s</p>
  </div>
</header>
<div class="wrap page-grid%s">
  %s
  <article class="prose">
%s
%s
  </article>
</div>
%s</main>
""" % (gl, esc(nav), esc(kind), esc(title), lede or esc(summary), meta["pages"][slug]["m"],
       ("<span>%d sections</span>" % len(secs)) if len(secs) >= 3 else "",
       "" if toc else " no-rail", toc, body, related_html(slug, meta), route_foot_html(slug)))
        page.append(footer_html())
        with open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(page))

    nf = head_html("404", "Page not found", "That page is not here.") + chrome_top("index").replace('data-page="index"', 'data-page="404"').replace(' aria-current="page"', '') + """<main id="main"><header class="page-head"><div class="wrap"><p class="kind">Error 404</p><h1>That page is not here.</h1><p class="lede">The address may have changed in the redesign. Every page is listed in the menu above, or start again from the home page.</p><p><a class="btn btn-primary" href="index.html">Go to the home page</a></p></div></header></main>
""" + footer_html()
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(nf)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print("built %d pages -> %s" % (len(PAGES) + 1, OUT))


if __name__ == "__main__":
    build()
