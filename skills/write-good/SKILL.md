---
name: write-good
description: Write or edit the posts, articles, and marketing copy Lachie publishes, from his own material and words.
---

# Write Good

Write the posts, articles, and marketing copy Lachie publishes to these rules,
then read the draft once and fix what breaks one. The words after "not" are the
tell, and a reworded tell is the same tell. Every fact in an example is
invented. Docs and pull requests belong to `technical-writing`. For a page meant
to be found by search, also read `../seo/references/pages.md`, and
`../seo/references/ai-answers.md` if AI answers should cite it.

Rule numbers are stable ids. A removed rule leaves a gap.

## Material

1. Write from what he said, wrote, or linked. Each fact, name, number, and quote
   traces to it. "About 40 users" in his notes stays "about 40 users", not
   "dozens of teams".
2. State his material as fact, without citing it. "It runs offline", not "The
   README says it runs offline".
3. An experience, opinion, reason, quote, or number comes from him. Where the
   piece needs one he has not given, write `> TODO: why did you build it?` and
   keep going, not "I built it after one too many late nights".
4. A note that reads two ways is a `TODO` too. For "free until March", write
   `> TODO: is March free or paid?`, not "free through March".
5. List the `TODO`s when you hand over, each a question he can answer aloud.
6. In a draft he hands over, change what he asked to change and list each
   change. The rest stays as he wrote it, em dashes included.
7. Keep each claim, its evidence, and its certainty when you edit.
8. Take his voice from a piece he names for it. Never go looking for his
   writing.
9. Match the reader and the medium, and use only the formatting the medium
   shows. A Bluesky post is plain text.
10. Open each link. Check each name, path, command, version, count, quote, and
    attribution against its source.
11. A style rule he names, such as an author to follow or a paragraph length,
    outranks every rule below.

## Voice

12. State the conclusion early, then give the evidence, mechanism, consequence,
    and next step the reader needs. "The new parser is three times faster on
    files over 10 MB", not "After a lot of testing, some interesting results
    emerged".
13. Use the real name of each tool, file, command, and term. "Turborepo", not
    "the build tool". His consultancy is "Hellotimber", one word, never
    "Hello Timber".
14. Match confidence to the evidence. State a supported claim, a blocker, or a
    recommendation plainly, and label a preference or a guess. "The retry loop
    discards the error." "I'd use tabs here, but that's taste."
15. Decide plainly about his own work. When asking someone to change theirs,
    give the impact and a fix. "This breaks installs on Node 24. Pinning 2.3.1
    fixes it.", not "It would be great if this could be looked at".
16. Use contractions, plain verbs, and sentence case. "It's out.", not "We are
    pleased to announce that it is now available".
17. A short verdict is fine, and so is a long sentence when the cause needs one.
18. Take questions, parentheses, humor, enthusiasm, informality, and a
    counterpoint from his material. Add nothing to sound human: no forced
    rhythm, fragment, typo, or "in my experience".
19. Keep every sentence the reader needs, and no more.
20. Start a reply with the answer. "Yes, it runs offline.", not "Great question!
    Let's take a look". Cut praise that does not change the answer.
21. End on the decision, the ask, a concrete question, what is ready, or thanks.
    "Reply if the export drops a row.", not "I hope this helps", "Feel free to
    reach out with any questions", or a signature.

## Words

22. Use the concrete word, never "honest", "load-bearing", or "seam": accurate
    or candid, required or structural, boundary or interface.
23. Give the action, fact, or result, not delve, fostering, garner, interplay,
    pivotal, showcase, abstract tapestry, testament, underscore, or promotional
    vibrant. "The team fixed 40 bugs before launch", not "a testament to the
    team's care".
24. Back crucial, enduring, enhance, intricate, significant, quick, simple, and
    easy with the evidence: why it matters, how long it lasts, what improved,
    what makes it complex, the measured change. "Builds dropped from 90 seconds
    to 20", not "a significant speedup".
25. Use the plain word, not unlock, elevate, supercharge, seamless, robust,
    leverage, utilize, empower, streamline, cutting-edge, game-changing, or
    reimagined. "Reads your CSV files as they are", not "seamlessly leverage
    your data".
26. Name the mechanism, not bedrock, endgame, flywheel, gold-plating, north
    star, wedge as product jargon, evacuate for code that moved, or ratchet
    where the mechanism has a clearer name. "The number we report, time to first
    deploy", not "our north star".
27. Keep a technical term that names a concrete thing: test harness, vector
    index, graphics surface, language primitive, monotonic ratchet. Judge
    substrate, locus, modality, paradigm, and scaffold the same way.
28. Use fewer words for the same meaning. "To", not "in order to". "Because",
    not "due to the fact that". Cut "Additionally", "It is important to note",
    "Of course", "Certainly", and a closing line about a promising future.
29. Use one name for one thing and repeat it. "The phone" each time, not "the
    phone", then "the device", then "the handset".
30. Say "is" or "has". "Is the entry point" and "has 40 plugins", not "serves as
    the entry point" or "boasts 40 plugins".

## Punctuation

31. Use a comma or a period in your sentences, never an em dash, an en dash, or
    a spaced hyphen. "The cache was stale, so the build failed."
32. Use a colon to introduce a list, an example, a definition, output, or a
    label's value. "It works.", not "The verdict: it works".
33. Write two sentences where a semicolon or a long parenthesis would go. A
    semicolon separates list items that hold commas. Parentheses hold a version,
    a unit, a citation, or a short aside.
34. Use straight quotes. A hyphen joins a compound word or a range.
35. Use an exclamation mark rarely, for real thanks, readiness, or a product's
    own voice.
36. Leave punctuation inside code, commands, paths, quotations, and tool output
    as it is.

## Sentences

37. Keep one thought per sentence. Split one the reader has to reread.
38. Name who did it when it matters. "I dropped the index during the migration",
    not "mistakes were made in the migration".
39. Use the exact verb or the number in place of an adverb. "Cuts load time from
    4 seconds to 1", not "significantly improves load time".
40. Use the literal phrase where one exists: actor, action, result. "Signups
    fell 12% in March", not "the data tells a story". "The parser rejects tabs",
    not "the parser chokes on tabs".
41. Write whole sentences with their articles and verbs. "It needs no config
    file.", not "No config. No fuss." "It uploads the file, parses it, then
    indexes it.", not "upload → parse → index".
42. Use one hedge, where the evidence is thin. "It may fail on Windows", not "it
    could potentially fail in some cases".
43. List as many items as there are, which is often not three. "It runs offline
    and needs no account.", not "fast, simple, and reliable".
44. Name the real items. "Invoices and receipts", not "everything from invoices
    to insights".
45. Start with the point. "The cache was stale.", not "Here's the thing: the
    cache was stale." "The API allows 60 requests a minute.", not "It's worth
    noting that the API is rate limited". The next fact, not "Let's dive in".
46. State the result. "Every job failed.", not "The result? Chaos."
47. State what is true. "It's a phone with a two-day battery.", not "It's not
    just a phone, it's a statement". "The next review covered billing.", not
    "The reviews didn't stop there." Keep a contrast when someone claimed the
    first half.
48. State the consequence. "Caches results, so a repeat query takes 5 ms", not
    "caches results, ensuring a seamless experience".
49. Describe the idea. "Users don't believe the totals", not "the Trust Gap".
50. Name the source of someone else's claim, or drop the attribution. "The
    Postgres docs say", not "experts say".
51. Give the fact, mechanism, measurement, or decision behind a judgment. "p95
    latency is 40 ms", not "performance is great". "Files a claim in 2 minutes,
    down from 20", not "saves you time".
52. Tell what happened, in order. "The fix took three weeks because the retry
    loop discarded the error.", not "After weeks of struggle, we finally cracked
    it".
53. Write sentences only this piece could hold. "Every release runs 1,200
    tests.", not "We care about quality".

## Shape

54. Open on the subject and stop when it ends, with no preview and no recap.
55. Let the material set each section's size and form. No two sections share a
    skeleton, such as a claim, three bullets, and a closing line.
56. End a paragraph on its last fact or the next step. "I deleted the cache
    layer on Friday.", not "Sometimes the best code is the code you never
    write".
57. Give a lesson as his own, from his material, in the first person. "I'd hire
    the second engineer sooner.", not "Ultimately, building is about people".
58. Use paragraphs for narrative, a numbered list for a sequence, and bullets
    for a set, with items parallel. A sentence, not "**Speed:** It is fast."
59. Name the section's subject in a heading no other post could carry, and add
    to the sentence under it. "What the cache costs", not "Why This Matters" or
    "What came out of it".
60. Carry emphasis in word order, not bold, italics, or emoji.
61. Say a thing once. Keep a reason when it changes what the reader does.

## Copy

62. Open on the reader's problem or on what the thing is. "Your invoices live in
    three tools.", not "In today's fast-paced world, data matters".
63. Write to one reader, in that reader's words. "It's for a team that ships
    every week.", not "Whether you're a startup or an enterprise".
64. Use proof he can show: his numbers, a named customer, a real quote, or a
    `TODO`. "412 teams ran it last month", not "Trusted by thousands".
65. Give a label, button, or link the shortest name for its thing. "Idea", not
    "An idea, to find anywhere". "Create an invoice", not "Get started today".
66. Add helper text only where he asked for it or the reader cannot act without
    it. It never repeats the control or the image beside it.
67. When asking the reader for something, name the thing, where it arrives, and
    where to enter it, in one sentence. "Enter the 6-digit code we emailed you."
68. Write a post in plain sentences. "Acme Grid 2 is out. It starts in 0.8
    seconds.", not "Thrilled to announce Acme Grid 2!" with a rocket, three
    hashtags, and a line break after each sentence.
69. Begin an email with why he is writing. "Your 3.2.0 release breaks our CSV
    import.", not "I hope this email finds you well".

## Examples

<examples>
<example>
<material>
Notes for a post: wrote a script that renames my scanned receipts by date and
vendor. 1,140 files so far. the OCR gets about 1 vendor name in 30 wrong so I
check those by hand.
</material>
<draft>
I wrote a script that renames my scanned receipts by date and vendor. It has
renamed 1,140 files so far. The OCR gets about 1 vendor name in 30 wrong, so I
check those by hand.

> TODO: what made you write it?
</draft>
<rationale>Each fact is in the notes. They give no reason for writing the
script, so the draft asks for one.</rationale>
</example>
<example>
<material>
The Acme Grid README, for its home page: opens CSV and Parquet in the browser.
No upload, no account. Files over 2 GB fail.
</material>
<draft>
Title: Open a CSV or Parquet file in your browser

Acme Grid opens CSV and Parquet files of up to 2 GB. Nothing is uploaded, and
you don't need an account.

Button: Open a file
</draft>
<rationale>It says what the product does, what it doesn't ask for, and where it
stops. The button names its action.</rationale>
</example>
<example>
<material>
Release notes for Acme Grid 2, for a Bluesky post: startup was 4 s, now 0.8 s.
Runs on Windows. Config moved to grid.toml, a breaking change.
</material>
<draft>
Acme Grid 2 is out. It starts in 0.8 seconds, down from 4, and it runs on
Windows. The config moved to grid.toml, which is a breaking change.
</draft>
<rationale>Bluesky shows no formatting, so it is plain text. The breaking change
is in because the reader has to act on it.</rationale>
</example>
<example>
<material>
Voice memo for an article: we cached API responses for a week. Hit rate was 4
percent because every user asks something different. It added a Redis server and
caused two outages. I took it out on Friday. I should have measured the hit rate
before building it.
</material>
<draft>
We cached API responses for a week and got a hit rate of 4%, because every user
asks something different. The cache added a Redis server and caused two outages,
so I took it out on Friday. I should have measured the hit rate before I built
it.
</draft>
<rationale>It opens on what happened and ends on his own lesson, which is in the
memo. Each cause shares a sentence with its result.</rationale>
</example>
<example>
<material>
His draft, with the ask "fix the typos": I rewrote the parser twice—the first
version was to slow. Honestly, it was embarassing.
</material>
<draft>
I rewrote the parser twice—the first version was too slow. Honestly, it was
embarrassing.

Changes: "to slow" is now "too slow", and "embarassing" is now "embarrassing".
</draft>
<rationale>The em dash and "Honestly" are his, so they stay. These rules govern
your sentences, not his.</rationale>
</example>
</examples>
