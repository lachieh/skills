# Playbook for better rankings

For a site that passes `baseline.md`. The baseline makes pages eligible. This
raises where they rank, and it repeats. Steps 1 to 3 set the target, 4 to 6 do
the work, and 7 decides the next round.

## 1. Set the goal

Write one sentence naming the searcher, what they look for, and what the site
wants them to do next. Put it in the project's product document as the goal that
competing work is ranked by. Without it, agents treat search defects as minor.

Complete when the human has confirmed the sentence.

## 2. Record the starting point

Save these with the date and the deployed version, before any change:

- indexed pages, and the reasons for exclusions, from Search Console;
- queries, impressions, clicks, and average position for the last 28 days;
- the pages that rank now for each target query;
- what AI engines answer, using rule 16 of `ai-answers.md`.

A new site has mostly empty numbers. Record them as empty.

## 3. Choose the queries

1. List the questions the audience types, in their words. Take them from Search
   Console, autocomplete, "People also ask", forums, and the human.
2. Open the results for each one. Note who ranks, what kind of page wins, and
   what every result lacks.
3. Keep a query when the site has, or can get, something those pages lack. A new
   site starts with specific queries: "murals in Huntsville" before "murals".
4. Give each query one page. Two pages for one query compete with each other.

Complete when each kept query has a page, existing or planned, and one sentence
on why that page deserves to rank.

## 4. Build the pages that can win

- **Find the site's own evidence**: data it collected, work it did, prices it
  paid, tests it ran. That is what competitors cannot copy.
- **Build hubs.** A hub answers the broad query, such as a city, category, or
  topic, and links to every detail page under it. For a directory, the hub is
  usually the page with the search demand, so finish hubs before adding records.
- **Generate pages from data only when each one stands alone.** A page made from
  a template needs facts its siblings do not have. Google treats near-identical
  pages for each city or keyword as doorway abuse, and mass-produced pages
  without added value as scaled content abuse.
- **Go deep before going wide.** Finish a few hubs, with complete records, real
  images, and credits, before starting the next ones.
- **Publish comparisons that hold up.** Compare on the same criteria, dated, with
  the site's own limits included.

Write each page with `pages.md`.

## 5. Connect them

- Link hub to detail, detail to hub, and related details to each other, with
  link text that names the destination.
- Keep every page that matters within three clicks of the homepage. This is a
  working limit, not a Google rule.
- After publishing, add links from the existing pages that already get traffic.

## 6. Earn mentions

Links and mentions from other sites help engines find and trust a new site.

1. Open the pages that rank for the target queries, and the sources AI answers
   cite. List the directories, guides, and organizations that name competitors
   and not this site.
2. Give each one a reason: a correction, a dataset, a map, or a page that serves
   its readers. People and organizations featured on the site are the first to
   tell.
3. Claim the profiles the audience checks, with the same name, description, and
   URL on each.
4. Draft the outreach and stop. The human approves and sends it.

Never buy links, trade them in bulk, or post them by automation. Google treats
all three as link spam.

## 7. Measure and choose the next work

Compare equal periods, 2 to 4 weeks after a release and then monthly. Name the
other changes that shipped in between, and do not credit one change with a
movement that several could explain.

| What the data shows | Do next |
| --- | --- |
| Not discovered | Add internal links, then check the sitemap |
| Discovered, not crawled | Check server speed and endless filter URLs, link it from stronger pages |
| Crawled, not indexed | Make the page more useful or merge it. Check for a duplicate |
| Indexed under another URL | Fix the canonical, redirects, and internal links |
| Indexed, no impressions | The query has no demand or the page does not match it. Return to step 3 |
| Impressions, average position 5 to 20 | Best return. Add what the higher pages have and this lacks, then link to it |
| Good position, few clicks | Rewrite the title and description to match the query |
| Clicks, no action | Fix the page for the visitor. Search has done its part |
| Ranks, but AI answers omit it | Read the sources they cite, then `ai-answers.md` |

Put the work in one ranked list that the project generates from its own data,
such as impressions, missing facts, and hub size, and take the top item. When
Search Console has no data yet, rank by evidence on the page and say that the
ranking is a proxy.

Complete when the results are recorded beside the starting point, the next item
is chosen, and the next check has a date.
