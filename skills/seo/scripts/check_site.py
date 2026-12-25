#!/usr/bin/env python3
"""Check a site against the machine-checkable part of the SEO baseline.

Usage: python3 check_site.py https://example.com [--pages 60] [--private /team] [--json out.json]

Reads robots.txt and every sitemap, then fetches a sample of pages spread over
the site's URL families. The sample mixes sitemap URLs with internal links, so
a public page that is missing from the sitemap is still checked. Name each path
that is meant to stay out of search with --private. Sends only GET requests,
without cookies. Exits 1 when it finds a failure.

FAIL blocks a page from search or breaks a signal. WARN needs a person to judge.
"""

import argparse
import collections
import concurrent.futures
import gzip
import html.parser
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET

AGENT = "Mozilla/5.0 (compatible; site-check/1.0)"
CRAWLERS = ["Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot",
            "Claude-User", "PerplexityBot", "Perplexity-User"]
MAX_BYTES = 60_000_000
MAX_SITEMAPS = 200
WORKERS = 6


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


DIRECT = urllib.request.build_opener(NoRedirect)
FOLLOW = urllib.request.build_opener()


def get(url, follow=False):
    """Return (status, headers, body). Status 0 means the request failed."""
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,*/*"})
    try:
        with (FOLLOW if follow else DIRECT).open(request, timeout=30) as response:
            status, headers, body = response.status, response.headers, response.read(MAX_BYTES)
    except urllib.error.HTTPError as error:
        status, headers, body = error.code, error.headers, error.read(MAX_BYTES)
    except (OSError, ValueError) as error:
        return 0, {}, str(error).encode()
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return status, headers, body


def get_all(urls, follow=False):
    """Fetch URLs a few at a time and return their responses in order."""
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(lambda url: get(url, follow), urls))


class Page(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.title, self.h1, self.words = "", 0, 0
        self.meta, self.robots, self.links, self.canonicals = {}, [], [], []
        self.icon, self.json_ld = False, []
        self._in = None
        self._skip = 0
        self._svg = 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = {name: value or "" for name, value in attrs}
        if tag == "svg":
            self._svg += 1
        elif tag == "title" and not self._svg:
            self._in = "title"
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag == "meta":
            name = (attrs.get("name") or attrs.get("property") or "").lower()
            if name in ("robots", "googlebot", "bingbot"):
                self.robots.append(attrs.get("content", "").lower())
            elif name:
                self.meta.setdefault(name, attrs.get("content", "").strip())
        elif tag == "link":
            rel = attrs.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(attrs.get("href", ""))
            if "icon" in rel or "apple-touch-icon" in rel:
                self.icon = True
        elif tag == "script" and attrs.get("type", "").lower() == "application/ld+json":
            self._in = "json"
            self.json_ld.append("")
        elif tag in ("script", "style", "template"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag == "svg":
            self._svg = max(0, self._svg - 1)
        elif tag == "script" and self._in == "json":
            self._in = None
        elif tag == "title" and not self._svg:
            self._in = None
        elif tag in ("script", "style", "template"):
            self._skip = max(0, self._skip - 1)

    def handle_data(self, data):
        if self._in == "title":
            self.title += data
        elif self._in == "json":
            self.json_ld[-1] += data
        elif not self._skip:
            self.words += len(data.split())


def clean(url):
    """Compare URLs without fragments, and treat an empty path as /."""
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc.lower(), parts.path or "/", parts.query, ""))


def family(url):
    """Group URLs that share a template: /murals/a and /murals/b are /murals/*."""
    parts = [part for part in urllib.parse.urlsplit(url).path.split("/") if part]
    if len(parts) < 2:
        return "/" + "".join(parts)
    return f"/{parts[0]}" + "/*" * (len(parts) - 1)


def spread(urls, limit):
    """Take URLs from each family in turn, so one large family cannot fill the sample."""
    groups = collections.defaultdict(list)
    for url in urls:
        groups[family(url)].append(url)
    queues = [group[:: max(1, len(group) // limit)] for group in groups.values()]
    picked = []
    for turn in range(limit):
        for queue in queues:
            if turn < len(queue) and len(picked) < limit:
                picked.append(queue[turn])
    return picked


class Report:
    def __init__(self):
        self.findings = collections.OrderedDict()

    def add(self, level, message, url=""):
        self.findings.setdefault((level, message), []).append(url)

    def fail(self, message, url=""):
        self.add("FAIL", message, url)

    def warn(self, message, url=""):
        self.add("WARN", message, url)


def read_sitemaps(roots, origin, report):
    entries, dates, seen, queue = [], [], set(), list(roots)
    while queue and len(seen) < MAX_SITEMAPS:
        batch = [url for url in dict.fromkeys(queue) if url not in seen][: MAX_SITEMAPS - len(seen)]
        queue = [url for url in queue if url not in seen and url not in batch]
        seen.update(batch)
        for address, (status, _, body) in zip(batch, get_all(batch)):
            try:
                if status != 200:
                    raise ValueError(f"status {status}")
                root = ET.fromstring(body)
            except (ET.ParseError, ValueError) as error:
                report.fail(f"sitemap cannot be read ({error})", address)
                continue
            for node in root:
                values = {child.tag.rsplit("}", 1)[-1]: (child.text or "").strip() for child in node}
                if not values.get("loc"):
                    continue
                if root.tag.endswith("sitemapindex"):
                    queue.append(values["loc"])
                    continue
                entries.append(clean(values["loc"]))
                if values.get("lastmod"):
                    dates.append(values["lastmod"])
    if queue:
        report.warn(f"stopped after {MAX_SITEMAPS} sitemap files", origin)
    for url, count in collections.Counter(entries).items():
        if count > 1:
            report.fail("listed more than once in the sitemap", url)
        if not url.startswith(origin + "/"):
            report.fail("sitemap URL is on another origin", url)
    if len(dates) > 5 and len(set(dates)) == 1:
        report.warn(f"all {len(dates)} sitemap lastmod values are identical, which suggests a build date", dates[0])
    return list(dict.fromkeys(entries)), len(dates), len(seen)


def excluded(headers, page):
    rules = ",".join([*(headers.get_all("X-Robots-Tag") or []), *page.robots]).lower()
    return bool(re.search(r"\b(noindex|none)\b", rules))


def check_page(url, response, report, listed, images):
    """Check one page and return its Page, or None when it is not indexable HTML."""
    status, headers, body = response
    if 300 <= status < 400:
        if listed:
            report.fail("sitemap URL redirects", f"{url} -> {headers.get('Location')}")
        return None
    if status != 200:
        report.fail(f"{'sitemap URL' if listed else 'linked URL'} returned {status}", url)
        return None
    if "html" not in headers.get("Content-Type", ""):
        return None
    page = Page(body.decode("utf-8", "replace"))
    if excluded(headers, page):
        if listed:
            report.fail("sitemap URL carries noindex", url)
        else:
            report.fail("linked page carries noindex and is not under a --private path", url)
        return None
    canonicals = {clean(urllib.parse.urljoin(url, link)) for link in page.canonicals}
    if not canonicals:
        report.fail("no canonical link", url)
    elif len(canonicals) > 1:
        report.fail("more than one canonical link", url)
    elif canonicals != {clean(url)}:
        if listed:
            report.fail("sitemap URL has a canonical that names another page", f"{url} -> {canonicals.pop()}")
        return None
    if not listed:
        report.fail("indexable page is linked but missing from the sitemap", url)
    if not page.title.strip():
        report.fail("no title", url)
    if not page.meta.get("description"):
        report.warn("no meta description", url)
    if page.h1 != 1:
        report.warn(f"{page.h1} h1 headings", url)
    if page.words < 50:
        report.warn("under 50 words in the served HTML", url)
    image = page.meta.get("og:image", "")
    if not image:
        report.warn("no og:image", url)
    elif not image.startswith("https://"):
        report.fail("og:image is not an absolute https URL", url)
    else:
        images[image].append(url)
    if not page.json_ld:
        report.warn("no JSON-LD", url)
    for block in page.json_ld:
        try:
            json.loads(block)
        except ValueError:
            report.fail("JSON-LD does not parse", url)
    return page


def check_site(site, limit, private=()):
    report = Report()
    status, _, body = get(site, follow=True)
    if status != 200:
        report.fail(f"homepage returned {status or body.decode()}", site)
        return report, {}
    parts = urllib.parse.urlsplit(site)
    origin = f"{parts.scheme}://{parts.netloc.lower()}"
    status, headers, _ = get(origin + "/")
    if 300 <= status < 400:
        target = urllib.parse.urlsplit(urllib.parse.urljoin(origin, headers.get("Location", "")))
        if target.netloc.lower() != parts.netloc.lower() or target.scheme != parts.scheme:
            origin = f"{target.scheme}://{target.netloc.lower()}"

    host = origin.split("://")[1]
    other = host[4:] if host.startswith("www.") else "www." + host
    for address in (f"http://{host}/", f"https://{other}/"):
        if address == origin + "/":
            continue
        status, headers, _ = get(address)
        if status == 200:
            report.fail("duplicate origin serves pages instead of redirecting", address)

    robots = urllib.robotparser.RobotFileParser()
    status, _, body = get(origin + "/robots.txt")
    text = body.decode("utf-8", "replace") if status == 200 else ""
    if status != 200:
        report.fail(f"robots.txt returned {status}", origin + "/robots.txt")
    robots.parse(text.splitlines())
    roots = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", text)
    if not roots:
        report.fail("robots.txt names no sitemap", origin + "/robots.txt")
        roots = [origin + "/sitemap.xml"]
    entries, dated, files = read_sitemaps(roots, origin, report)

    home = clean(origin + "/")
    known, images, pages = set(entries), collections.defaultdict(list), {}
    if entries and home not in known:
        report.fail("homepage is missing from the sitemap", home)
    first = list(dict.fromkeys([home, *spread([u for u in entries if u.startswith(origin + "/")], limit)]))
    linked = collections.OrderedDict()
    for url, response in zip(first, get_all(first)):
        page = check_page(url, response, report, url in known or url == home, images)
        if not page:
            continue
        pages[url] = page
        queries = set()
        for href in page.links:
            try:
                target = clean(urllib.parse.urljoin(url, href.strip()))
            except ValueError:
                continue
            if not target.startswith(origin + "/"):
                continue
            path = urllib.parse.urlsplit(target).path
            if any(path == root or path.startswith(root + "/") for root in private):
                continue
            if urllib.parse.urlsplit(target).query:
                queries.add(target)
            elif target not in known:
                linked[target] = True
        if len(queries) > 50:
            report.warn("links to more than 50 query-string URLs, which multiplies crawl work", url)
    unlisted = spread([u for u in linked if robots.can_fetch("Googlebot", u) and u not in first], limit)
    for url, response in zip(unlisted, get_all(unlisted)):
        page = check_page(url, response, report, False, images)
        if page:
            pages[url] = page

    for crawler in CRAWLERS:
        blocked = [url for url in pages if not robots.can_fetch(crawler, url)]
        if blocked:
            report.fail(f"robots.txt blocks {crawler} from {len(blocked)} of {len(pages)} sampled pages", blocked[0])
    for label, value in (("title", lambda p: p.title.strip()), ("meta description", lambda p: p.meta.get("description", ""))):
        groups = collections.defaultdict(list)
        for url, page in pages.items():
            if value(page):
                groups[value(page)].append(url)
        for shared in groups.values():
            if len(shared) > 1:
                report.warn(f"{label} shared by {len(shared)} pages", ", ".join(shared[:3]))
    if len(pages) > 3 and len(images) == 1:
        report.warn("every sampled page shares one og:image", next(iter(images)))
    sampled = list(images)[:20]
    for image, (status, headers, _) in zip(sampled, get_all(sampled, follow=True)):
        if status != 200 or not headers.get("Content-Type", "").startswith("image/"):
            report.fail(f"og:image does not load (status {status})", image)

    if home in pages:
        if not pages[home].icon and get(origin + "/favicon.ico", follow=True)[0] != 200:
            report.fail("no favicon", home)
        if '"WebSite"' not in "".join(pages[home].json_ld):
            report.warn("homepage JSON-LD has no WebSite, which sets the site name", home)
    missing = origin + "/site-check-page-that-does-not-exist"
    status, _, _ = get(missing, follow=True)
    if status not in (404, 410):
        report.fail(f"an unknown path returns {status} instead of 404", missing)

    families = collections.Counter(map(family, entries))
    return report, {"origin": origin, "sitemapFiles": files, "sitemapUrls": len(entries), "datedUrls": dated,
                    "indexablePagesSampled": len(pages), "families": dict(families.most_common(20))}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("site", help="origin to check, such as https://example.com")
    parser.add_argument("--pages", type=int, default=60, help="sitemap pages to sample, and linked pages to sample")
    parser.add_argument("--private", action="append", default=[], metavar="PATH",
                        help="path that is meant to stay out of search, repeatable")
    parser.add_argument("--json", help="also write the result to this file")
    args = parser.parse_args()
    site = args.site if "://" in args.site else "https://" + args.site
    report, summary = check_site(site.rstrip("/"), args.pages, [path.rstrip("/") for path in args.private])

    for key, value in summary.items():
        print(f"{key}: {value}")
    ordered = sorted(report.findings.items(), key=lambda item: item[0][0])
    for (level, message), urls in ordered:
        print(f"\n{level} {message} ({len(urls)})")
        for url in urls[:5]:
            print(f"  {url}")
    failures = sum(level == "FAIL" for level, _ in report.findings)
    print(f"\n{failures} kinds of failure, {len(report.findings) - failures} kinds of warning")
    if args.json:
        with open(args.json, "w") as output:
            json.dump({"summary": summary, "findings": [
                {"level": level, "message": message, "urls": urls} for (level, message), urls in ordered
            ]}, output, indent=2)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
