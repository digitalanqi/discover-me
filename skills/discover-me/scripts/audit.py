#!/usr/bin/env python3
"""discover-me: check whether an AI agent can reach, read and verify a personal site.

Usage:
  audit.py audit <url-or-folder> [--json FILE] [--md FILE]
  audit.py text <url-or-folder> --out DIR
  audit.py compare <before.json> <after.json>

Standard library only. The score describes how reachable and verifiable the
site is for an agent. It is not a ranking prediction.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

USER_AGENT = "discover-me-audit/1.0"
# Bots that fetch pages to answer a question or build a search index.
ANSWER_BOTS = [
    "Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User",
    "PerplexityBot", "Perplexity-User", "Claude-SearchBot", "Claude-User",
]
# Bots that collect training data. Allowing or blocking them is the owner's choice.
TRAINING_BOTS = ["GPTBot", "ClaudeBot", "Google-Extended", "CCBot", "Bytespider"]
PROFILE_HOSTS = (
    "linkedin.com", "github.com", "gitlab.com", "x.com", "twitter.com",
    "behance.net", "dribbble.com", "scholar.google.com", "orcid.org",
    "youtube.com", "instagram.com", "medium.com", "substack.com",
    "huggingface.co", "zhihu.com", "xiaohongshu.com", "bilibili.com",
    "weibo.com", "juejin.cn", "mastodon.social", "bsky.app",
)
GENERIC_TITLES = {
    "home", "index", "portfolio", "welcome", "untitled", "my site",
    "website", "homepage", "首页", "主页",
}
MAX_PAGES = 30
SKIP_TEXT_TAGS = {"script", "style", "noscript", "template", "svg"}
BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "section", "br", "tr", "header", "footer"}
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*[A-Za-z]")
GROUPS = [
    ("access", "Access: can agents reach the site"),
    ("identity", "Identity: who this is, in machine-readable form"),
    ("readable", "Readable: is the content there without JavaScript"),
    ("proof", "Proof and contact: can claims be checked and the person reached"),
]


def bare_host(host):
    host = (host or "").lower()
    return host[4:] if host.startswith("www.") else host


def count_words(text):
    latin = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", text))
    cjk = len(re.findall(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", text))
    return latin + cjk // 2


class Page(HTMLParser):
    """What a fetcher that does not run JavaScript gets from one HTML document."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = None
        self.canonical = None
        self.lang = None
        self.h1 = 0
        self.links = []
        self.images = 0
        self.images_with_alt = 0
        self.jsonld = []
        self._text = []
        self._skip = 0
        self._in_title = False
        self._in_ld = False
        self._ld = []
        self._a = None
        self.raw = html
        try:
            self.feed(html)
            self.close()
        except Exception:
            pass
        joined = "".join(self._text)
        self.text_lines = "\n".join(" ".join(line.split()) for line in joined.split("\n") if line.strip())
        self.text = " ".join(joined.split())
        self.words = count_words(self.text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang") or self.lang
        elif tag == "title":
            self._in_title = True
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.description = (a.get("content") or "").strip()
        elif tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonical = a.get("href")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            self.images += 1
            if "alt" in a:
                self.images_with_alt += 1
        elif tag == "a" and a.get("href"):
            self._a = [a["href"], []]
        if tag == "script":
            self._in_ld = (a.get("type") or "").lower() == "application/ld+json"
            self._ld = []
            self._skip += 1
        elif tag in SKIP_TEXT_TAGS:
            self._skip += 1
        elif tag in BLOCK_TAGS:
            self._text.append("\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "a" and self._a:
            self.links.append((self._a[0], " ".join("".join(self._a[1]).split())))
            self._a = None
        if tag == "script":
            if self._in_ld:
                self.jsonld.append("".join(self._ld))
            self._in_ld = False
            self._skip = max(0, self._skip - 1)
        elif tag in SKIP_TEXT_TAGS:
            self._skip = max(0, self._skip - 1)
        elif tag in BLOCK_TAGS:
            self._text.append("\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_ld:
            self._ld.append(data)
        elif self._skip == 0:
            self._text.append(data)
            if self._a:
                self._a[1].append(data)

    def persons(self):
        found = []

        def walk(node):
            if isinstance(node, dict):
                kind = node.get("@type")
                kinds = kind if isinstance(kind, list) else [kind]
                if "Person" in kinds:
                    found.append(node)
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        for block in self.jsonld:
            try:
                walk(json.loads(block))
            except ValueError:
                continue
        return found


RETRIES = 3
RETRY_PAUSE = 1.5


def transient(status):
    """Error text for a status that says nothing about whether the page exists."""
    return f"HTTP status {status}" if status == 429 or status >= 500 else None


class Site:
    def __init__(self, target):
        self.target = target
        self.cache = {}
        self.errors = {}
        if re.match(r"https?://", target):
            parts = urllib.parse.urlsplit(target)
            self.mode = "url"
            self.origin = f"{parts.scheme}://{parts.netloc}"
            self.host = parts.netloc.lower()
            self.root = None
        else:
            if not os.path.isdir(target):
                raise SystemExit(f"Not a URL or a folder: {target}")
            self.mode = "dir"
            self.root = os.path.abspath(target)
            self.origin = None
            self.host = None

    def get(self, path):
        """Return (status, body) for a site-relative path."""
        if path in self.cache:
            return self.cache[path]
        if self.mode == "dir":
            rel = urllib.parse.unquote(path.split("?")[0].split("#")[0]).lstrip("/")
            full = os.path.normpath(os.path.join(self.root, rel))
            result = (404, "")
            if full == self.root or full.startswith(self.root + os.sep):
                if os.path.isdir(full):
                    full = os.path.join(full, "index.html")
                if os.path.isfile(full):
                    with open(full, "rb") as handle:
                        result = (200, handle.read().decode("utf-8", "replace"))
        else:
            url = self.origin + path
            result = (0, "")
            for attempt in range(RETRIES):
                result, error = self._fetch(url)
                if not error:
                    self.errors.pop(path, None)
                    break
                self.errors[path] = error
                if attempt + 1 < RETRIES:
                    time.sleep(RETRY_PAUSE * (attempt + 1))
        self.cache[path] = result
        return result

    def _fetch(self, url):
        """Return ((status, body), error). A set error means the answer is unknown, not a missing page."""
        request = urllib.request.Request(
            url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return (response.status, response.read(3_000_000).decode(charset, "replace")), None
        except urllib.error.HTTPError as error:
            return (error.code, ""), transient(error.code)
        except Exception as error:
            # Python builds without root certificates (common on macOS) fail every
            # HTTPS request; curl uses the system store and still verifies.
            if "CERTIFICATE_VERIFY_FAILED" in str(error):
                return self._curl(url)
            return (0, ""), str(error)

    def _curl(self, url):
        curl = shutil.which("curl")
        if not curl:
            return (0, ""), ("This Python cannot verify HTTPS certificates and curl is not installed. "
                             "Install certificates for Python (on macOS run 'Install Certificates.command') or install curl.")
        try:
            done = subprocess.run(
                [curl, "-sS", "-L", "--max-time", "20", "--max-filesize", "3000000", "-A", USER_AGENT,
                 "-H", "Accept: text/html,application/xhtml+xml,*/*;q=0.8", "-w", "\n%{http_code}", url],
                capture_output=True, timeout=30)
        except Exception as error:
            return (0, ""), str(error)
        body, _, code = done.stdout.decode("utf-8", "replace").rpartition("\n")
        if done.returncode != 0 or not code.strip().isdigit():
            return (0, ""), done.stderr.decode("utf-8", "replace").strip() or f"curl exited with {done.returncode}"
        status = int(code)
        return (status, body if status == 200 else ""), transient(status)
    def resolve(self, base_path, href):
        """Site-relative path for a same-site link, or None for anything else."""
        href = (href or "").strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
            return None
        joined = urllib.parse.urlsplit(urllib.parse.urljoin("https://site.invalid" + base_path, href))
        if joined.netloc == "site.invalid" or (self.host and bare_host(joined.netloc) == bare_host(self.host)):
            return joined.path or "/"
        return None


def is_html_path(path):
    ext = os.path.splitext(path)[1].lower()
    return ext in ("", ".html", ".htm")


def read_sitemap(site, path, depth=0):
    """Return (found, valid, paths) for a sitemap or sitemap index."""
    status, body = site.get(path)
    if status != 200 or not body.strip():
        return False, False, []
    try:
        root = ET.fromstring(body.encode("utf-8"))
    except ET.ParseError:
        return True, False, []
    locs = [el.text.strip() for el in root.iter() if el.tag.endswith("loc") and el.text]
    if root.tag.endswith("sitemapindex") and depth == 0:
        paths = []
        for loc in locs[:5]:
            paths += read_sitemap(site, urllib.parse.urlsplit(loc).path or "/", 1)[2]
        return True, True, paths
    if site.mode == "dir" and locs and not site.host:
        site.host = urllib.parse.urlsplit(locs[0]).netloc.lower() or None
    return True, True, [urllib.parse.urlsplit(loc).path or "/" for loc in locs]


def unknown(site, path, missing):
    """Detail text that separates 'the site has no such file' from 'the request failed'."""
    if path in site.errors:
        return f"{path} could not be fetched ({site.errors[path]}). This is a network failure, not a missing file."
    return missing


def check(group, cid, title, points, earned, detail, fix=""):
    earned = max(0, min(points, earned))
    status = "pass" if earned == points else ("fail" if earned == 0 else "partial")
    return {
        "id": cid, "group": group, "title": title, "points": points, "earned": earned,
        "status": status, "detail": detail, "fix": "" if status == "pass" else fix,
    }


def run_audit(target):
    site = Site(target)
    checks, notes = [], []

    # --- access ---------------------------------------------------------
    robots_status, robots_body = site.get("/robots.txt")
    has_robots = robots_status == 200 and bool(robots_body.strip()) and "<html" not in robots_body.lower()
    checks.append(check("access", "robots", "robots.txt exists", 5, 5 if has_robots else 0,
                        "Found." if has_robots else unknown(site, "/robots.txt", "No robots.txt was returned."),
                        "Add a robots.txt that states which crawlers may read the site and where the sitemap is."))
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(robots_body.splitlines() if has_robots else [])
    blocked = [bot for bot in ANSWER_BOTS if not parser.can_fetch(bot, "/")]
    checks.append(check("access", "answer-bots", "Search and answer bots are not blocked", 8,
                        8 if not blocked else 0,
                        "None of the checked bots is blocked." if not blocked else "Blocked from the home page: " + ", ".join(blocked),
                        "Remove the Disallow rules for these bots. They fetch pages when someone searches or asks about you."))
    if has_robots:
        training_blocked = [bot for bot in TRAINING_BOTS if not parser.can_fetch(bot, "/")]
        notes.append("Training crawlers blocked by robots.txt: " + (", ".join(training_blocked) if training_blocked else "none")
                     + ". Blocking or allowing them is your choice and does not change the score.")
    sitemap_lines = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_body) if has_robots else []
    checks.append(check("access", "robots-sitemap", "robots.txt points to the sitemap", 2, 2 if sitemap_lines else 0,
                        sitemap_lines[0] if sitemap_lines else "No Sitemap line.",
                        "Add a line such as: Sitemap: https://your-domain/sitemap.xml"))
    sitemap_path = urllib.parse.urlsplit(sitemap_lines[0]).path if sitemap_lines else "/sitemap.xml"
    found, valid, sitemap_paths = read_sitemap(site, sitemap_path or "/sitemap.xml")
    checks.append(check("access", "sitemap", "sitemap.xml exists and lists pages", 5,
                        5 if (valid and sitemap_paths) else (2 if found else 0),
                        f"{len(sitemap_paths)} URLs listed." if valid else ("Found but not valid XML." if found else unknown(site, sitemap_path or "/sitemap.xml", "No sitemap was returned.")),
                        "Publish a sitemap.xml that lists every page you want found."))
    sitemap_pages = [p for p in dict.fromkeys(sitemap_paths) if is_html_path(p)][:MAX_PAGES]
    broken = [p for p in sitemap_pages if site.get(p)[0] != 200]
    if sitemap_pages:
        earned = round(5 * (len(sitemap_pages) - len(broken)) / len(sitemap_pages))
        detail = "All listed pages load." if not broken else "Not loading: " + ", ".join(broken[:5])
    else:
        earned, detail = 0, "No sitemap pages to test."
    checks.append(check("access", "sitemap-pages", "Every page in the sitemap loads", 5, earned, detail,
                        "Remove dead URLs from the sitemap or restore the pages."))

    # --- pages ----------------------------------------------------------
    home_status, home_html = site.get("/")
    home = Page(home_html if home_status == 200 else "")
    if home_status != 200:
        if site.mode == "dir":
            raise SystemExit(f"No index.html found in {site.root}. Point the audit at the folder that holds the home page.")
        reason = site.errors.get("/") or f"HTTP status {home_status}"
        raise SystemExit(f"Could not load {site.origin}/ ({reason}). No score was produced.")
    if site.mode == "dir" and not site.host and home.canonical:
        site.host = urllib.parse.urlsplit(home.canonical).netloc.lower() or None
    candidates = list(sitemap_pages)
    for href, _ in home.links:
        path = site.resolve("/", href)
        if path and is_html_path(path):
            candidates.append(path)
    pages = {"/": home}
    for path in dict.fromkeys(candidates):
        if len(pages) >= MAX_PAGES:
            break
        if path in pages or path.rstrip("/") == "":
            continue
        status, body = site.get(path)
        if status == 200:
            pages[path] = Page(body)
    inner = {p: pg for p, pg in pages.items() if p != "/"}

    # --- identity -------------------------------------------------------
    title = " ".join(home.title.split())
    title_ok = 10 <= len(title) <= 70 and title.lower() not in GENERIC_TITLES
    checks.append(check("identity", "title", "Home page title names the person and what they do", 4,
                        4 if title_ok else (2 if title and title.lower() not in GENERIC_TITLES else 0),
                        f"\u201c{title}\u201d ({len(title)} characters)." if title else "No title.",
                        "Use a title of 10 to 70 characters with your name and role, for example \u201cName \u00b7 Role at Company\u201d."))
    desc = home.description or ""
    checks.append(check("identity", "description", "Home page has a meta description", 4,
                        4 if 50 <= len(desc) <= 200 else (2 if desc else 0),
                        f"{len(desc)} characters." if desc else "No meta description.",
                        "Write one or two sentences (50 to 200 characters) saying who you are, what you do and for whom."))
    checks.append(check("identity", "canonical", "Home page declares a canonical URL", 3, 3 if home.canonical else 0,
                        home.canonical or "No canonical link.",
                        "Add <link rel=\"canonical\" href=\"https://your-domain/\"> so www and non-www copies count as one page."))
    checks.append(check("identity", "lang", "Page language is declared", 2, 2 if home.lang else 0,
                        home.lang or "No lang attribute on <html>.", "Add lang to the <html> tag, for example <html lang=\"en\">."))
    persons = home.persons()
    person = persons[0] if persons else {}
    name = person.get("name") if isinstance(person.get("name"), str) else ""
    job = person.get("jobTitle") if isinstance(person.get("jobTitle"), str) else ""
    same_as = person.get("sameAs") or []
    same_as = [same_as] if isinstance(same_as, str) else [s for s in same_as if isinstance(s, str)]
    checks.append(check("identity", "person", "Structured data describes a Person with a name", 6, 6 if name else 0,
                        f"Person: {name}" if name else "No schema.org Person with a name in JSON-LD.",
                        "Add a JSON-LD block of type Person with name, jobTitle, url and sameAs."))
    checks.append(check("identity", "job-title", "Structured data states a job title", 3, 3 if job else 0,
                        job or "No jobTitle.", "Add jobTitle to the Person, using the title you actually hold."))
    checks.append(check("identity", "same-as", "Structured data links to other profiles", 3, 3 if same_as else 0,
                        ", ".join(same_as) if same_as else "No sameAs.",
                        "List your LinkedIn, GitHub or other public profiles in sameAs so agents can cross-check you."))

    # --- readable -------------------------------------------------------
    checks.append(check("readable", "text", "Home page text is present without JavaScript", 10,
                        10 if home.words >= 150 else (5 if home.words >= 50 else 0),
                        f"{home.words} words in the raw HTML.",
                        "Put the main text in the HTML itself. Many agents do not run JavaScript, so text added by scripts is invisible to them."))
    checks.append(check("readable", "h1", "Home page has a main heading", 3, 3 if home.h1 >= 1 else 0,
                        f"{home.h1} h1 element(s).", "Add an <h1> that states the main point of the page."))
    if home.images:
        ratio = home.images_with_alt / home.images
        earned, detail = (4 if ratio >= 0.8 else (2 if ratio >= 0.4 else 0)), f"{home.images_with_alt} of {home.images} images have alt text."
    else:
        earned, detail = 4, "No <img> elements on the home page."
    checks.append(check("readable", "alt", "Images carry alt text", 4, earned, detail,
                        "Describe each meaningful image in its alt attribute. Use alt=\"\" for purely decorative ones."))
    lowered = home.text.lower()
    checks.append(check("readable", "name-visible", "The name in structured data also appears on the page", 4,
                        4 if name and name.lower() in lowered else 0,
                        "Visible." if name and name.lower() in lowered else ("No structured name to compare." if not name else f"\u201c{name}\u201d is not in the page text."),
                        "Use the same name in the visible text and in the structured data. Agents distrust data they cannot see on the page."))
    tokens = [t for t in re.findall(r"[A-Za-z\u4e00-\u9fff]{3,}", job.lower())]
    hit = sum(1 for t in tokens if t in lowered)
    checks.append(check("readable", "job-visible", "The job title in structured data also appears on the page", 4,
                        4 if tokens and hit / len(tokens) >= 0.5 else 0,
                        f"{hit} of {len(tokens)} title words are visible." if tokens else "No structured job title to compare.",
                        "State the same role in the visible text."))

    # --- proof and contact ----------------------------------------------
    hrefs = [href for pg in pages.values() for href, _ in pg.links]
    home_hrefs = [href for href, _ in home.links]
    mailto = [h for h in home_hrefs if h.lower().startswith("mailto:")]
    visible_email = EMAIL_RE.search(home.text)
    obfuscated = "__cf_email__" in home.raw or "email-protection" in home.raw
    contact_link = any(re.search(r"contact|联系", (h + " " + t).lower()) for h, t in home.links)
    if mailto or visible_email:
        earned, detail = 6, "An email address is readable."
    elif obfuscated:
        earned, detail = 0, "The email is hidden by an obfuscation script (for example Cloudflare Email Address Obfuscation), so agents cannot read it."
    elif contact_link:
        earned, detail = 3, "A contact link exists, but no email address is readable."
    else:
        earned, detail = 0, "No readable way to contact the person on the home page."
    checks.append(check("proof", "contact", "A contact method is readable", 6, earned, detail,
                        "Show an email address as plain text or a mailto link. If your host obfuscates emails, turn that off or add another channel."))
    profiles = sorted({bare_host(urllib.parse.urlsplit(h).netloc) for h in hrefs
                       if any(bare_host(urllib.parse.urlsplit(h).netloc).endswith(host) for host in PROFILE_HOSTS)})
    checks.append(check("proof", "profiles", "Links to public profiles", 4, 4 if profiles else 0,
                        ", ".join(profiles) if profiles else "No links to LinkedIn, GitHub or similar profiles.",
                        "Link at least one public profile that confirms the same name and role."))
    norm = lambda url: url.rstrip("/").lower()
    link_set = {norm(h) for h in hrefs}
    missing = [s for s in same_as if norm(s) not in link_set]
    checks.append(check("proof", "same-as-visible", "Profiles in structured data are also visible links", 3,
                        3 if same_as and not missing else 0,
                        "All sameAs URLs are linked on the site." if same_as and not missing else ("No sameAs to compare." if not same_as else "Not linked: " + ", ".join(missing)),
                        "Add visible links for every sameAs URL, for example in the footer."))
    about = [h for h, t in home.links if re.search(r"(^|/)(cv|resume|about|bio)(/|\.|$)|简历|关于", (h + " " + t).lower())]
    checks.append(check("proof", "cv", "A CV or about page is linked from the home page", 4, 4 if about else 0,
                        about[0] if about else "No link to a CV, resume or about page.",
                        "Link a CV or about page from the home page, as HTML and not only as a PDF or image."))
    deep = [p for p, pg in inner.items() if pg.words >= 150 and not re.search(r"(^|/)(cv|resume|about|contact)(/|\.|$)", p.lower())]
    checks.append(check("proof", "work", "At least one page describes a piece of work in detail", 4, 4 if deep else 0,
                        f"{len(deep)} page(s) with 150+ words, for example {deep[0]}." if deep else "No inner page with 150 or more words about a project.",
                        "Write up one project as its own page: the problem, what you did yourself, and the result."))
    all_text = " ".join(pg.text for pg in pages.values())
    numbers = [n for n in re.findall(r"(?<![\w.])\d[\d,.]*\+?%?", all_text) if not re.fullmatch(r"(19|20)\d\d", n) and len(n.strip(",.")) > 0]
    checks.append(check("proof", "specifics", "The text contains concrete figures (heuristic)", 4,
                        4 if len(numbers) >= 5 else (2 if len(numbers) >= 2 else 0),
                        f"{len(numbers)} figures found, years excluded.",
                        "Where you have real numbers, state them: team size, users, time saved, results. Do not invent any."))

    # --- consistency notes ---------------------------------------------
    names = sorted({p.get("name") for pg in pages.values() for p in pg.persons() if isinstance(p.get("name"), str)})
    if len(names) > 1:
        notes.append("Structured data uses different names on different pages: " + ", ".join(names) + ".")
    titles = {}
    for path, pg in pages.items():
        titles.setdefault(" ".join(pg.title.split()), []).append(path)
    for text, paths in titles.items():
        if text and len(paths) > 1:
            notes.append(f"{len(paths)} pages share the title \u201c{text}\u201d: " + ", ".join(paths[:4]) + ".")

    unreachable = sorted(site.errors)
    if unreachable:
        notes.insert(0, "This result is incomplete: " + ", ".join(unreachable[:6]) + " could not be fetched after "
                     f"{RETRIES} attempts, so the checks that depend on them scored zero. Run the audit again.")
    groups = {}
    for key, label in GROUPS:
        items = [c for c in checks if c["group"] == key]
        groups[key] = {"label": label, "earned": sum(c["earned"] for c in items), "points": sum(c["points"] for c in items)}
    return {
        "tool": "discover-me-audit", "version": 1, "target": target, "mode": site.mode,
        "score": sum(c["earned"] for c in checks), "max": sum(c["points"] for c in checks),
        "groups": groups, "checks": checks, "notes": notes, "unreachable": unreachable,
        "pages": [{"path": p, "words": pg.words, "title": " ".join(pg.title.split())} for p, pg in pages.items()],
    }


MARK = {"pass": "pass", "partial": "partial", "fail": "FAIL"}
DISCLAIMER = ("This score measures whether an agent can reach, read and verify the site. "
              "It does not measure or promise search ranking or recommendations.")


def render_markdown(result):
    out = [f"# discover-me audit: {result['target']}", "", f"**Score: {result['score']} / {result['max']}**", ""]
    if result.get("unreachable"):
        out += ["**This result is incomplete.** Some requests failed, see Notes. Run the audit again.", ""]
    out += ["| Area | Score |", "|---|---|"]
    for key, _ in GROUPS:
        g = result["groups"][key]
        out.append(f"| {g['label']} | {g['earned']} / {g['points']} |")
    out.append("")
    for key, label in GROUPS:
        out += [f"## {label}", "", "| Check | Result | Points | Detail |", "|---|---|---|---|"]
        for c in result["checks"]:
            if c["group"] == key:
                out.append(f"| {c['title']} | {MARK[c['status']]} | {c['earned']}/{c['points']} | {c['detail']} |")
        out.append("")
    todo = [c for c in result["checks"] if c["status"] != "pass"]
    if todo:
        out += ["## What to fix, largest gain first", ""]
        for c in sorted(todo, key=lambda c: c["earned"] - c["points"]):
            out.append(f"- **{c['title']}** (+{c['points'] - c['earned']}): {c['fix']}")
        out.append("")
    if result["notes"]:
        out += ["## Notes", ""] + [f"- {n}" for n in result["notes"]] + [""]
    out += [f"Pages read: {len(result['pages'])}.", "", DISCLAIMER, ""]
    return "\n".join(out)


def render_compare(before, after):
    out = ["# discover-me: before and after", "", f"**Score: {before['score']} \u2192 {after['score']} (of {after['max']})**", "",
           "| Area | Before | After |", "|---|---|---|"]
    for key, _ in GROUPS:
        b, a = before["groups"][key], after["groups"][key]
        out.append(f"| {a['label']} | {b['earned']} / {b['points']} | {a['earned']} / {a['points']} |")
    old = {c["id"]: c for c in before["checks"]}
    changed = [(old.get(c["id"]), c) for c in after["checks"] if old.get(c["id"]) and old[c["id"]]["earned"] != c["earned"]]
    if changed:
        out += ["", "## Checks that changed", "", "| Check | Before | After |", "|---|---|---|"]
        for b, a in changed:
            out.append(f"| {a['title']} | {b['earned']}/{b['points']} | {a['earned']}/{a['points']} |")
    still = [c for c in after["checks"] if c["status"] != "pass"]
    if still:
        out += ["", "## Still open", ""] + [f"- {c['title']}: {c['detail']}" for c in still]
    out += ["", DISCLAIMER, ""]
    return "\n".join(out)


def dump_text(target, out_dir):
    """Write what a non-JavaScript fetcher reads from each page, for a mirror read."""
    site = Site(target)
    result = run_audit(target)
    os.makedirs(out_dir, exist_ok=True)
    written = []
    for page in result["pages"]:
        status, body = site.get(page["path"])
        pg = Page(body if status == 200 else "")
        slug = page["path"].strip("/").replace("/", "_") or "home"
        slug = re.sub(r"[^A-Za-z0-9_.-]", "-", slug)
        path = os.path.join(out_dir, slug + ".txt")
        links, seen = [], set()
        for href, label in pg.links:
            if href not in seen:
                seen.add(href)
                links.append(f"- {label or '(no text)'} -> {href}")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(f"PATH: {page['path']}\nTITLE: {' '.join(pg.title.split())}\n"
                         f"META DESCRIPTION: {pg.description or ''}\nJSON-LD: {' '.join(' '.join(pg.jsonld).split())}\n\n"
                         f"BODY TEXT:\n{pg.text_lines}\n\nLINKS:\n" + "\n".join(links) + "\n")
        written.append(path)
    return written


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p_audit = sub.add_parser("audit", help="score a site")
    p_audit.add_argument("target")
    p_audit.add_argument("--json", dest="json_out")
    p_audit.add_argument("--md", dest="md_out")
    p_text = sub.add_parser("text", help="export page text for a mirror read")
    p_text.add_argument("target")
    p_text.add_argument("--out", required=True)
    p_compare = sub.add_parser("compare", help="compare two saved audits")
    p_compare.add_argument("before")
    p_compare.add_argument("after")
    args = parser.parse_args(argv)

    if args.command == "audit":
        result = run_audit(args.target)
        report = render_markdown(result)
        if args.json_out:
            with open(args.json_out, "w", encoding="utf-8") as handle:
                json.dump(result, handle, ensure_ascii=False, indent=2)
        if args.md_out:
            with open(args.md_out, "w", encoding="utf-8") as handle:
                handle.write(report)
        print(report)
    elif args.command == "text":
        for path in dump_text(args.target, args.out):
            print(path)
    else:
        with open(args.before, encoding="utf-8") as handle:
            before = json.load(handle)
        with open(args.after, encoding="utf-8") as handle:
            after = json.load(handle)
        print(render_compare(before, after))
    return 0


if __name__ == "__main__":
    sys.exit(main())
