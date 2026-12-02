#!/usr/bin/env python3
"""Render the workflow catalog as portable static HTML. Python 3.9+, stdlib only."""
import argparse
import json
import re
from datetime import date
from html import escape as h
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/RavaniRoshan/claude-code-ecosystem-guide"
LIVE = "https://ravaniroshan.github.io/claude-code-ecosystem-guide/"
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def indexed(items):
    result = {}
    for item in items:
        key = item["id"]
        require(re.fullmatch(SLUG, key) and key not in result, f"Invalid or repeated ID: {key}")
        result[key] = item
    return result


def checked_date(value):
    require(date.fromisoformat(value) <= date.today(), f"Future review date: {value}")


def validate(data):
    require(data["version"] == 2, "Unsupported catalog version")
    require(re.fullmatch(r"\d+\.\d+\.\d+", data["installer"]), "Pin the installer version")
    for repo, source in data["sources"].items():
        require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) and not repo.startswith("-"), repo)
        require(re.fullmatch(r"[0-9a-f]{40}", source["commit"]), f"Invalid pin for {repo}")
        checked_date(source["reviewed"])
    skills, integrations, kits = (indexed(data[key]) for key in ("skills", "integrations", "kits"))
    require(not skills.keys() & integrations.keys(), "Resource ID collision")
    for skill in skills.values():
        path = skill["path"]
        require(skill["repo"] in data["sources"], skill["repo"])
        require(re.fullmatch(r"[\w./-]+/SKILL\.md", path) and not path.startswith("/") and ".." not in path.split("/"), path)
    for item in integrations.values():
        checked_date(item["reviewed"])
        for key in ("docs", "endpoint"):
            url = item[key]
            require(urlsplit(url).scheme == "https" and urlsplit(url).hostname, url)
            require(re.fullmatch(r"[A-Za-z0-9.:/?_=&,%-]+", url), f"Unexpected URL character: {url}")
    for kit in kits.values():
        require(kit["skills"] and kit["steps"] and kit["check"] and kit["prompt"], kit["id"])
        for key, options in (("skills", skills), ("integrations", integrations)):
            ids = kit[key]
            require(len(ids) == len(set(ids)) and set(ids) <= options.keys(), f"{kit['id']}: invalid {key}")
    for key in ("skills", "integrations"):
        used = {name for kit in kits.values() for name in kit[key]}
        require(used == set(indexed(data[key])), f"Each {key} entry needs a workflow")
    return skills, integrations


def install(data, items):
    groups = {}
    for item in items:
        groups.setdefault(item["repo"], []).append(item["id"])
    lines = []
    for repo, names in groups.items():
        pin = data["sources"][repo]["commit"]
        lines.append(f'npx --yes skills@{data["installer"]} add {repo}@{pin} --skill {" ".join(names)} --agent claude-code --copy --yes')
    return "\n".join(lines)


def connect(item):
    return f'claude mcp add --scope local --transport http {item["id"]} "{item["endpoint"]}"'


def evidence(data, item):
    if "repo" not in item:
        return item["publisher"], item["docs"], item["reviewed"]
    repo = item["repo"]
    source = data["sources"][repo]
    return repo, f'https://github.com/{repo}/blob/{source["commit"]}/{item["path"]}', source["reviewed"]


def codebox(content, label):
    return f'''<div class="snippet"><div class="snip-head"><span>{h(label)}</span><button type="button" class="copy" hidden>Copy</button></div>
<pre tabindex="0"><code>{h(content)}</code></pre></div>'''


def layout(title, description, body, path="index.html", kit=False):
    prefix = "../" if kit else ""
    home = prefix + "index.html"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(title)} | Claude Code Field Guide</title>
<meta name="description" content="{h(description)}"><meta property="og:type" content="website">
<meta property="og:title" content="{h(title)} | Claude Code Field Guide"><meta property="og:description" content="{h(description)}">
<meta property="og:image" content="{LIVE}docs/assets/v2-catalog.png"><meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{LIVE}{'' if not kit else path}"><link rel="stylesheet" href="{prefix}site/guide.css">
<script defer src="{prefix}site/guide.js"></script></head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><nav class="wrap"><a class="brand" href="{home}"><span aria-hidden="true" class="mark">fg</span>Claude Code Field Guide</a>
<div class="links"><a href="{home}#workflows">Workflows</a><a href="{home}#catalog">Catalog</a><a href="{prefix}directory.html">Directory</a><a href="{REPO}">GitHub</a></div></nav></header>
<main id="main" class="wrap">{body}</main>
<footer class="wrap"><span>Claude Code Field Guide · Independent community guide</span><a href="{REPO}/blob/main/CONTRIBUTING.md">Curation and contributions →</a></footer>
<div role="status" class="sr-only" id="copy-status"></div></body></html>
'''


def kit_url(kit):
    return f'workflows/{kit["id"]}.html'


def render_resource(data, item, kits):
    skill = "repo" in item
    kind = "Skill" if skill else "MCP"
    owner, url, reviewed = evidence(data, item)
    related = [k for k in kits if item["id"] in k["skills"] + k["integrations"]]
    links = " · ".join(f'<a href="{kit_url(k)}">{h(k["title"])}</a>' for k in related)
    terms = " ".join([owner, item["id"], item["title"], item["fit"], item["category"], *(k["title"] for k in related)])
    return f'''<details id="resource-{item['id']}" class="resource" data-kind="{kind}" data-category="{h(item['category'])}" data-search="{h(terms)}">
<summary><span class="type">{kind}</span><span><strong>{h(item['title'])}</strong><small>{h(owner)}</small></span><span class="summary-fit">{h(item['fit'])}</span></summary>
<div class="resource-body"><p>{h(item['note'])}</p><p><a href="{h(url)}">{"Pinned skill source" if skill else "Provider setup guide"} →</a> · Reviewed <time>{reviewed}</time></p>
{codebox(install(data,[item]) if skill else connect(item), "Project install" if skill else "Optional connection")}
<p>Used in {links}</p></div></details>'''


def catalog_page(data, skills, integrations):
    kits = data["kits"]
    categories = sorted({i["category"] for i in [*skills.values(), *integrations.values()]})
    options = "".join(f'<option>{h(c)}</option>' for c in categories)
    cards = []
    for kit in kits:
        terms = " ".join([kit["category"], kit["title"], kit["output"], *kit["skills"], *kit["integrations"]])
        cards.append(f'''<a class="kit-card" data-search="{h(terms)}" href="{kit_url(kit)}"><span class="eyebrow">{h(kit["category"])}</span>
<h3>{h(kit["title"])}</h3><p>{h(kit["output"])}</p><span class="card-end">{len(kit["skills"])} skills<span aria-hidden="true">→</span></span></a>''')
    featured = kits[0]
    sample = "".join(f'<li>{h(skills[name]["title"])}</li>' for name in featured["skills"])
    rows = "\n".join(render_resource(data, v, kits) for v in sorted([*skills.values(),*integrations.values()], key=lambda v:v["title"]))
    legacy = ",".join(re.findall(r'<section class="domain" id="([^"]+)"', (ROOT/"directory.html").read_text(encoding="utf-8")) + ["recipes"])
    body = f'''<div id="legacy-anchors" hidden data-ids="{h(legacy)}"></div>
<section class="hero"><div><div class="eyebrow edition">Field guide / Edition 02</div>
<h1>Claude Code<br><em>workflow kits.</em></h1><p class="lead">Choose the job in front of you. Get a small set of skills, exact install commands and a first task to try.</p>
<a class="cta" href="#workflows">Find a workflow ↓</a></div>
<aside class="featured"><span class="eyebrow">Featured workflow</span><h2>{h(featured['title'])}</h2>
<ol>{sample}</ol><a href="{kit_url(featured)}">Open this kit <span>→</span></a></aside></section>
<div class="ledger"><span><b>{len(kits)}</b> workflow kits</span><span><b>{len(skills)}</b> pinned skills</span><span><b>{len(integrations)}</b> optional connections</span></div>
<section id="workflows" class="section"><div class="section-head"><div><span class="eyebrow">By task</span><h2>Workflow kits</h2></div>
<label class="control" data-filter-controls hidden>Find a workflow<input type="search" id="kit-search" placeholder="Try Expo or migration"></label></div>
<div class="kit-grid">{"".join(cards)}</div><p class="filter-status" role="status" id="kit-count"></p></section>
<section id="catalog" class="section"><div class="section-head"><div><span class="eyebrow">By tool</span><h2>Skill and integration catalog</h2></div></div>
<p class="intro">Open an entry for its source, setup and the workflows that use it.</p>
<div class="filter-row" data-filter-controls hidden><label class="control">Search catalog<input type="search" id="resource-search" placeholder="Skill, provider or use case"></label>
<label class="control">Type<select id="kind"><option value="">All types</option><option>Skill</option><option>MCP</option></select></label>
<label class="control">Category<select id="category"><option value="">All categories</option>{options}</select></label></div>
<p class="filter-status" role="status" id="resource-count"></p>{rows}</section>
<aside class="directory-link"><div><span class="eyebrow">The original field guide</span><h2>Ecosystem directory</h2><p>Browse the wider collection of repositories for music, video, research and other domains.</p></div><a class="cta" href="directory.html">Browse the directory →</a></aside>'''
    return layout("Workflow kits and skill catalog", "Task-based Claude Code kits with pinned skill installs, optional integrations and a first task to try.", body)


def workflow_page(data, kit, skills, integrations):
    items = [skills[key] for key in kit["skills"]]
    entries = []
    for item in items:
        owner, url, reviewed = evidence(data, item)
        entries.append(f'<li><a href="{h(url)}">{h(item["title"])} →</a><p>{h(item["fit"])}</p><small>{h(owner)} · Reviewed {reviewed}</small></li>')
    optional = []
    for key in kit["integrations"]:
        item = integrations[key]
        optional.append(f'<h3>{h(item["title"])}</h3><p>{h(item["fit"])} {h(item["note"])}</p>{codebox(connect(item),"Terminal")}<p><a href="{h(item["docs"])}">Provider setup →</a></p>')
    optional_html = ""
    if optional:
        optional_html = '<section><h2>Optional connections</h2><p>You can supply the same context as a local file or pasted excerpt. To connect a service, run its command in the project and check its status with <code>/mcp</code> inside Claude Code.</p>' + "".join(optional) + "</section>"
    steps = "".join(f'<li>{h(step)}</li>' for step in kit["steps"])
    body = f'''<article class="kit-page"><a class="back" href="../index.html#workflows">← All workflows</a>
<header><div class="eyebrow">{h(kit["category"])} / Workflow kit</div><h1>{h(kit["title"])}</h1><p class="lead">{h(kit["output"])}</p></header>
<div class="kit-columns"><div class="kit-main"><section><h2>Install the skills</h2>
<p>From the project you want to work in, use Node.js 22.20 or later, npm and Git. Run the block below to copy the selected skills into <code>.claude/skills/</code>. Existing copies with the same names can be replaced.</p>
{codebox(install(data,items),"Project terminal")}<p>Start Claude Code in that project and enter <code>/skills</code> to check the installed names.</p></section>
<section><h2>Try it on your project</h2><p><strong>Bring along</strong> · {h(kit["needs"])}</p><ol class="steps">{steps}</ol>{codebox(kit["prompt"],"Starter prompt")}</section>
<section class="result"><h2>Check the result</h2><p>{h(kit["check"])}</p></section>
{optional_html}</div><aside class="kit-aside"><div class="eyebrow">In this kit</div><ul>{"".join(entries)}</ul></aside></div></article>'''
    return layout(kit["title"], kit["output"], body, kit_url(kit), kit=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on invalid data or stale generated pages")
    args = parser.parse_args()
    data = json.loads((ROOT/"data/catalog.json").read_text(encoding="utf-8"))
    skills, integrations = validate(data)
    pages = {"index.html": catalog_page(data, skills, integrations)}
    for kit in data["kits"]:
        pages[kit_url(kit)] = workflow_page(data, kit, skills, integrations)
    stale = []
    for name, content in pages.items():
        path = ROOT/name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(name)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(content, encoding="utf-8")
    orphans = {p.relative_to(ROOT).as_posix() for p in (ROOT/"workflows").glob("*.html")} - pages.keys()
    if stale or orphans:
        raise SystemExit("Regenerate stale pages or remove retired workflows: " + ", ".join(stale + sorted(orphans)))
    print(f'{len(pages)} pages, {len(skills)} skills, {len(integrations)} integrations')


if __name__ == "__main__":
    main()
