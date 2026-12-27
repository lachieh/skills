# AI answers

For pages AI answers should cite: AI Overviews, AI Mode, ChatGPT, Claude,
Perplexity, Copilot. Also called AIO, GEO, or AEO. Google calls it SEO, so
`pages.md` applies in full. Read 4 December 2026. Rules 1 to 9 are the engines'
own documentation. Rules 10 to 16 come from openaeo's audits of 29 companies and
two studies. Both outrank remembered tactics. The words after "not" are the
tell. Rule numbers are stable ids.

1. Google answers from its Search index. A page is eligible when it is indexed,
   allowed a snippet, and its site has not opted out with the Search generative
   AI control in Search Console.
2. `nosnippet` and `max-snippet` also keep text out of Google's answers.
   `Google-Extended` limits training and grounding outside Search and does not
   affect Search.
3. Allow each engine's crawler in `robots.txt`: `OAI-SearchBot` for ChatGPT
   search, `Claude-SearchBot` and `Claude-User`, `PerplexityBot`, Bing's for
   Copilot. `GPTBot` and `ClaudeBot` are training only.
4. Put the words in the HTML the server sends, and check with `curl -s <url>`.
   OpenAI, Anthropic, and Perplexity document no JavaScript rendering.
5. Put prices, limits, and versions in visible text, outside tabs, expandable
   menus, and images.
6. Give each page one main subject.
7. Answer first, in one or two sentences. Bing: "Avoid long introductions before
   addressing the main topic." Asked whether it opens a 3 GB file: "No. Acme
   Grid opens files up to 2 GB."
8. Make the sentences that carry the answer and its key facts stand alone when
   lifted out, with the subject named and each number given its unit and date.
   "Acme Grid 2 opens files up to 2 GB.", not "It handles up to 2". The rest
   keep their pronouns.
9. Keep each fact current and identical on every page of his.
10. Title the page with the question in the asker's words for their problem.
    "How do I open a Parquet file without Python?", not "Acme Grid features". In
    16 of the 29 audits, engines named the company far less for the buyer's
    words than for the category's.
11. Say who it is for, who it is not for, and what it cannot do. Compare in a
    table with his own row filled in. A fact about someone else comes from a
    page you opened, or it is a `TODO`.
12. Open each cited page and find the words that support the sentence.
13. Cite research a reader can open. Someone else's unpublished numbers shape
    the page and stay out of it. His own numbers go in.
14. When an AI answer has a fact about him wrong, check his own pages first.
    They were the source in 13 of the 29 audits.
15. Put statistics, quotations, and sources where the reader needs them. Adding
    them to win citations had no measured effect (C-SEO Bench, arXiv 2506.11097:
    "largely ineffective"), nor did schema added for AI (Ahrefs, 2026) or
    `llms.txt` (Google Search "ignores" it). Write one page for a question and
    its variants, for people.
16. Before and after publishing, ask each engine the question in a fresh
    session, more than once. Note whether it cites the page, names him, and has
    his facts right.
