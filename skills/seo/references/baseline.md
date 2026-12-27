# Baseline for every site

What every public site needs, whatever it sells. Facts about Google come
from its documentation, read 25 December 2026
(developers.google.com/search/docs). Recheck a fact there before you build on it.

## Run it

1. List every public route, and every kind of record that gets its own page.
   Mark each one public or private. This list is the inventory.
2. Run the checker against production, naming each private path:

   ```sh
   python3 <this skill>/scripts/check_site.py https://<domain> --private /login
   ```

   It samples each kind of page and compares internal links with the sitemap.
   It reads served HTML only, so it does not see rendered pages, consoles, or
   real crawler traffic.
3. Compare the inventory with the full sitemap, in both directions.
4. Work through the sections below. Fix failures in this order: access,
   indexing, page heads, then the rest.
5. Turn each fix into a test in the project, so a new route cannot ship without
   a title, a canonical, and a sitemap entry.
6. Deploy and run the checker again. Sign up for the consoles with `consoles.md`
   if that has not happened yet. It does not wait for the other steps.

Complete when the checker reports no failures on production, every warning is
fixed or explained, the inventory equals the sitemap, and each console has
accepted the sitemap or is waiting on a named human action.

## Access

- One origin serves the site. `http://` and the other of `www` and the bare
  domain redirect to it permanently.
- The served HTML holds the page's text, links, title, and canonical before any
  JavaScript runs. Check with `curl -s`.
- `robots.txt` returns 200, names the sitemap by absolute URL, and allows search
  and AI retrieval crawlers. Blocking training crawlers is the human's choice.
  `ai-answers.md` says which crawler does what.
- The CDN lets real crawlers in. A faked user agent proves nothing either way.
  Read verified-bot traffic in the CDN's analytics.
- An unknown path returns 404, not a 200 page that says "not found". A page that
  moved returns a 301 to its replacement. Keep redirects for at least a year.
- Navigation uses `<a href>`. Google does not click buttons, so a "load more"
  list also needs linked pages.

## Indexing

- No public page carries `noindex`, in the HTML or in `X-Robots-Tag`. Look for
  freshness windows, review gates, empty states, and feature flags that add it.
- Private pages need access control. `noindex` keeps a page out of results, not
  out of reach. Google must be able to fetch a page to see its `noindex`, so a
  path that `robots.txt` blocks can still be listed by its URL.
- Staging stays out of search behind a login or a site-wide `noindex`. Check
  that production did not inherit it.
- Every indexable page has one absolute canonical link, to itself. A duplicate
  names the original. Redirects, canonicals, internal links, and the sitemap all
  use the same URL.
- Each page of a paginated list has its own URL and its own canonical. Page two
  does not name page one.
- Filters and sorts can multiply into endless URLs. Link single filters if they
  are useful, submit combinations through a form, and point the canonical of a
  filtered view at the plain list.

## Sitemap

- It lists every canonical public URL once, and nothing else: no redirects,
  filters, or private pages.
- It is generated from the same data as the pages, not kept by hand.
- One file holds at most 50,000 URLs or 50 MB uncompressed. Past that, serve an
  index with child files.
- `lastmod` is the day the page's content last changed. Google uses it only when
  it is consistently accurate, so leave it out when the day is unknown and never
  use the build time. Google ignores `priority` and `changefreq`.
- A site whose images matter adds `image:image` entries to its pages.
- Building it does not slow the site. A large sitemap is cached and refreshed in
  the background.

## Page heads

- One function builds every public head, and a test fails when a public route
  does not use it.
- Each page has its own title and description. `pages.md` says how to write
  them.
- Each page has Open Graph and Twitter tags, with an absolute image URL that
  returns 200. Give each page its own 1200 × 630 image, generated from its
  content and cached by a hash of that content.
- The homepage links a square favicon larger than 48 × 48 px, as ICO or PNG.
  Google's list of supported formats leaves out SVG, so ship one beside it.

## Structured data

- Each page has one JSON-LD graph, with stable absolute `@id` values that
  connect its records.
- The homepage has `WebSite`, which sets the site name in Google, and
  `Organization` or `Person`.
- Use the most specific type that is true of the page. Everything in the markup
  is visible on the page.

## Speed

- Core Web Vitals targets from Google: LCP within 2.5 seconds, INP under 200 ms,
  CLS under 0.1. Judge them on field data in Search Console. A new site has
  none, so use a lab run and say so.
- Cache anonymous HTML at the edge only once it holds nothing about the visitor.
  Cookies, credentials, and private routes bypass the cache.

## Consoles

The site is verified in Google Search Console and Bing Webmaster Tools, its
sitemap is accepted in both, and IndexNow sends changes from production. Sign up
as soon as the domain resolves, with `consoles.md`.

## Watch for regressions

- CI covers the head, the canonical, `noindex`, and the inventory against the
  sitemap.
- A schedule reruns the checker on production and reports new failures.
- Rerun the baseline when routes, templates, publication rules, or the CDN
  change.
