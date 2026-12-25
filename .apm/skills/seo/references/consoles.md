# Sign up for the search consoles

Do this for every public site, as soon as its domain resolves. Google collects
data from the moment a property is added, so an early signup saves the first
weeks of history. Provider facts were read 25 December 2026. Steps marked
"seen" come from setting up a site with 10,000 pages that month.

| Service | What it covers | Address |
| --- | --- | --- |
| Google Search Console | Google, AI Overviews, AI Mode | search.google.com/search-console |
| Bing Webmaster Tools | Bing, and Copilot, which answers from its index | www.bing.com/webmasters |
| IndexNow | Change notices to Bing, Yandex, and others, not Google | www.indexnow.org |
| Yandex Webmaster | Yandex, when the audience uses it | webmaster.yandex.com |

ChatGPT, Claude, and Perplexity have no console here. Being reachable by their
crawlers is the whole setup, and `ai-answers.md` covers it.

## Who does what

The human signs in, picks the account that will own the site, and accepts each
provider's terms. The agent does the rest: DNS records, sitemaps, settings, and
checks.

1. Check what exists first: verification TXT records in DNS, a
   `google-site-verification` or `msvalidate.01` tag on the homepage, and any
   signed-in browser session.
2. Open every service in the shared browser at once, one tab each, and ask for
   all the sign-ins in one message. Never ask for a password in chat.
3. Carry on with other work, and finish each service as its sign-in lands.
4. A button that also accepts terms belongs to the human. Name the button and
   link the terms. Yandex's Verify button does this (seen).

## Google Search Console

1. Add a **Domain** property, which covers every subdomain and both protocols.
   DNS is the only way to verify one.
2. Add the TXT record beside the existing ones, and leave it in place. Google
   rechecks it, and access lapses when it goes.
3. Confirm the record through a public resolver, then verify:
   `dig +short TXT <domain> @1.1.1.1`.
4. Submit the absolute sitemap URL. "Couldn't fetch" can show at first and
   clear within minutes (seen). If it stays, fetch the sitemap yourself and check
   the CDN for blocks. The discovered count should match your own count.
5. In Settings, open Search generative AI and confirm the site is included.
6. Inspect the homepage and the few pages that matter most, note each verdict,
   and request indexing. There is a daily quota, and repeating a request does
   not speed it up.

A verdict describes the last indexed version, not the live page. Use the live
test for the page as it is now. Sitewide reports take days to fill.

## Bing Webmaster Tools

1. Bing can import sites from Search Console, but that grants it access to the
   human's Google properties. Prefer adding the site directly.
2. Verify it with a method the console offers, preferably DNS.
3. Submit the sitemap, then inspect the same priority pages.

## IndexNow

1. Check whether the CMS or the CDN already sends it. If so, turn that on and
   stop here.
2. Otherwise generate a key of 8 to 128 letters, digits, and hyphens. Serve it
   as plain text at `https://<domain>/<key>.txt`, open to everyone.
3. Send each canonical URL when its page is added, changed, or removed, from
   production only. One POST takes up to 10,000 URLs. Queue them, and retry with
   a delay.
4. Send every public URL once at launch, then only changes.

A 200 means received, and a 202 means the key is still being checked. Neither
means indexed. A 403 points at the key file or the CDN. It can also clear on a
later retry with nothing changed (seen).

## Yandex Webmaster

1. Add the exact origin. Yandex treats `www` and the bare domain as two sites.
2. Add its TXT record, confirm it in DNS, and hand the Verify button to the
   human.
3. Submit the sitemap and the priority pages. Both can sit "in queue" for days
   (seen).

## Connect the data

Where the project will monitor search itself, create read-only credentials:

- Google: an OAuth grant with the `webmasters.readonly` scope for
  `sc-domain:<domain>`. The URL Inspection API reports the indexed version only.
  Google's Indexing API is for job postings and livestreams, so leave it out.
- Bing: an API key from the console's settings.

Store them the way the project stores its other secrets. `project-operations`
covers projects on the bootstrap architecture.

## Finish

Record this table in the project's repository, with a date on every value and
"unknown" where a console shows nothing:

| Service | Verified | Sitemap | Discovered | Indexed | Priority pages | Waiting on |
| --- | --- | --- | --- | --- | --- | --- |

Then schedule read-only checks for 2 days, 2 weeks, and 4 weeks later. On the
site this comes from, Google had indexed all five requested pages within 2 days,
while its sitewide count was still processing.

Complete when every service is verified with its sitemap accepted, or is waiting
on one named human action, and the first check is scheduled.
