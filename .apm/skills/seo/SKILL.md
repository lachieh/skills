---
name: seo
description: Get a site indexed, ranked, and cited by search engines and AI answers. Use for AIO, sitemap generation, llms.txt, markdown negotiation, when launching or auditing a public site, setting up Google Search Console or Bing Webmaster Tools, when a change adds or alters public pages, or when asked to improve rankings, indexing, or AI visibility.
---

# SEO

Two jobs. The **baseline** is what every public site needs, and it is finished
when every item passes. The **playbook** raises a site's rankings, and it
repeats for as long as the site competes.

## Pick the references

| Work | Read |
| --- | --- |
| Add or adapt agent-readable routes in a new or existing gateway. Reuse canonical public URLs and existing robots and sitemap handlers. | [Agent surfaces](references/agent-surfaces.md) |
| Launch or audit a site, or change its public routes | `references/baseline.md` |
| Sign up for Search Console, Bing, Yandex, or IndexNow, or submit a sitemap | `references/consoles.md` |
| Improve the rankings of a site that passes the baseline | `references/playbook.md` |
| Write or edit a page meant to be found | `references/pages.md`, with `write-good` |
| Get cited by ChatGPT, Claude, Perplexity, Copilot, or AI Overviews | `references/ai-answers.md` |

A new project takes the baseline and the consoles first, then the playbook. A
project's own SEO skill or spec adds to these files, and it wins where the two
disagree.

## Rules

1. Every public page is indexable. Only private pages carry `noindex`, and a
   thin, unreviewed, or empty public page is still public. Improve the page
   instead of hiding it.
2. A public page kept out of search is the first defect to fix. Raise it the
   moment you find it, name the rule that causes it, and challenge that rule,
   even when the project wrote it on purpose. Do not file it as editorial
   backlog.
3. Build the list of public pages from the routes and the data, then compare
   the sitemap with it. An audit that starts from the sitemap cannot see what
   the sitemap omits.
4. Submitted, discovered, crawled, indexed, ranked, and cited are six separate
   facts. Report each with its source and date, and report one you cannot see
   as unknown.
5. Check production. A fix on staging has changed nothing in search.
6. Never promise a rank, and never invent a date, review, author, or number to
   earn one.
7. Ask the human before outreach, a paid tool, or accepting a provider's terms.

## Finish

Report what passed, what you fixed, and what stays unknown. For each step only
the human can take, such as a console sign-in, open the page for them and name
the one action. Record the baseline measurements and the next check date in the
project's repository, so the next run compares against them.
