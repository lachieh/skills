#!/usr/bin/env python3
"""Stop hook: keep working when a reply ends by offering reversible work, by
leaving a to-do list of in-scope work, by handing the human a credential
step the agent has not tried itself, by leaving finished work uncommitted
until the human reviews it, by handing the human a merge that does not
deploy, by naming a defect it found and saying it left the defect alone, or by
stopping short of a production step the human approved in their last message.

Claude Code and Codex both run this on Stop with the same JSON on stdin and
read the same `{"decision": "block", "reason": ...}` answer from stdout.
"""

import json
import re
import sys

OFFER = re.compile(
    r"\b(say the word|want me to|do you want me to|should i|shall i|would you like me to|"
    r"if you(?:'d| would)? like,? i(?:'ll| can| will)|let me know if you(?:'d| would)? (?:like|want)|"
    r"tell me (?:when|if) you(?:'d| would)? (?:want|rather|prefer)|i can also\b[^.?!]*\bif you|"
    r"(?:if|once|when) you(?:'re)? (?:approve|agree|okay|ok|happy)\b[^.?!]*\bi(?:'ll| can| will)\b)",
    re.IGNORECASE,
)

PERSONAL_STEP = re.compile(
    r"\b(?:passkeys?|terms (?:of (?:service|use)|and conditions)|(?:store|developer|legal) agreements?|"
    r"(?:accept|agree to|sign) (?:the |these )?(?:new )?(?:terms|agreements?)|"
    r"(?:store|legal|privacy|compliance|data safety) declarations?|"
    r"declarations? (?:answers?|needs? your (?:confirmation|approval))|"
    r"(?:confirm|submit) (?:the |these )?declarations?)\b",
    re.IGNORECASE,
)

# An offer about one of these still needs the human, so the turn may end on it.
NEEDS_HUMAN = re.compile(
    PERSONAL_STEP.pattern + r"|\b(deploy|release|production|prod\b|publish|send|email|post\b|tweet|reply to|"
    r"force[- ]push|drop\b|wipe|credential|password|token|secret|sign[- ]?in|log[- ]?in|"
    r"pay|purchase|buy|billing|approve (?:the |this |that )?(?:pr|pull request|payment|charge))",
    re.IGNORECASE,
)

# A reply that hands the human a credential step the agent can usually do itself.
CREDENTIAL_HANDOFF = re.compile(
    r"\b(permission (?:rule|setting)s?|allow (?:it|the \w+|this|that) in (?:claude code|the permission)|"
    r"paste (?:the|a|your|it)\b[^.?!]*\b(?:token|key|secret|credential)|"
    r"(?:run|deploy|do) (?:it|this|that) yourself|with any [^.?!]*\btoken\b)",
    re.IGNORECASE,
)

# A reply that leaves finished work uncommitted, or holds the commit for the human's review.
UNCOMMITTED = re.compile(
    r"\b(?:nothing (?:has been|is|was) (?:yet )?committed|"
    r"(?:changes?|work|edits?|fix(?:es)?|it|everything|they|these|this)\b[^.?!]{0,40}?\b"
    r"(?:remains?|are|is|stays?|left)\s+(?:\w+\s+){0,2}uncommitted|"
    r"wait for your (?:feedback|review|go[- ]ahead|approval|ok|okay|sign[- ]?off)\b[^.?!]*\bbefore "
    r"(?:committing|pushing|opening|merging))",
    re.IGNORECASE,
)

# A reply that hands the human the merge of a pull request.
MERGE_HANDOFF = re.compile(
    r"\b(?:tell me to merge|(?:i )?(?:haven't|have not|didn't|did not) merged?|"
    r"(?:ready|waiting) for you to merge|(?:once|when|after|if) you merge|"
    r"(?:step|decision) (?:is|that's|left (?:is|for you)) yours[^.?!]*\bmerg|"
    r"(?:needs?|awaits?|waiting (?:on|for)) your (?:merge|go[- ]ahead to merge)|"
    r"(?:it's|it is|is) (?:ready|green) (?:to|for you to) merge|ready to merge\b[^.?!]*\byou)",
    re.IGNORECASE,
)
# A merge the reply says deploys, which still needs the human's authorization.
MERGE_DEPLOYS = re.compile(
    r"\bmerg\w*\b[^.?!]*\b(?:deploys?|deploying|production|prod\b|goes live|go live)\b",
    re.IGNORECASE,
)

LEFT_ALONE = re.compile(
    r"\b(?:i (?:haven't|have not|didn't|did not) (?:changed?|fixed|fix|addressed|address) (?:it|that|this|them|those)\b|"
    r"(?:this|the) (?:pr|pull request|change|fix) (?:doesn't|does not) (?:change|fix|address) (?:it|that|this|them)\b|"
    r"i(?:'d| would) fix (?:it|that|this|them|those) next\b)",
    re.IGNORECASE,
)
READ_ONLY = re.compile(
    r"\b(?:read[- ]only(?=[.:,]|$| (?:review|audit|analysis|check|task|interrogate)\b)|"
    r"(?:stay|remain|keep (?:it|this)) read[- ]only|"
    r"review only|(?:don't|do not) (?:edit|modify|change anything|make (?:any )?changes))\b",
    re.IGNORECASE,
)
LEFT_FOR_A_REASON = re.compile(
    r"\b(?:already (?:correct|right|works|retries)|intentional\w*|on purpose|by design|"
    r"(?:handles|behaves|works) [^.?!]{0,64}?(?:correctly|as (?:intended|expected))|"
    r"you (?:said|asked|told)|third[- ]party|upstream|(?:can't|cannot|couldn't) reproduce|read[- ]only)\b",
    re.IGNORECASE,
)
HUMAN_STEP = re.compile(
    r"(?<![\w-])(?:deploy\w*|release|released|production|prod|publish\w*|credentials?|password|token|secret|"
    r"sign[- ]?in|log[- ]?in|billing|purchase|payment|email|destructive|wipe|force[- ]push)(?![\w-])",
    re.IGNORECASE,
)
DEFECT = re.compile(
    r"\b(?P<resolved>(?:no(?: longer)?|zero|not|without|fixed|resolved)(?: (?:a|an|the|any|new|test))? )?"
    r"\b(?:fail(?:s|ed|ing|ures?)?|broken|break(?:s|ing)?|errors?(?! (?:messages?|handling)\b)|bugs?|"
    r"slow\w*|retired|deprecated|wrong|missing|stale|firing|can't|cannot|won't|isn't working|"
    r"not working|haven't been|hasn't been|crash\w*|timed? out)\b"
    r"(?! (?:is|are) (?:now )?(?:fixed|resolved)\b)",
    re.IGNORECASE,
)

# A heading that introduces work the agent left undone.
LEFTOVER_HEADING = re.compile(
    r"^\s*(?:#+\s*|\*\*)?(?:still to do|left to do|to ?do|next steps?|open items?|remaining(?: work| items)?|"
    r"suggested order|follow[- ]?ups?|loose ends)\b[^\n]*$",
    re.IGNORECASE | re.MULTILINE,
)
LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(.+)$")

GRANT = re.compile(
    r"^(?:(?:yes|ok(?:ay)?|please)[, ]+)*(?:"
    r"i (?:explicitly )?(?:approve|authori[sz]e)|you (?:have (?:my )?(?:explicit )?approval|are authori[sz]ed)|"
    r"consider this (?:explicit )?approval|(?:production |prod )?(?:release |deploy(?:ment)? )?(?:is )?approved|"
    r"go ahead|handle it|see [^.?!]{0,40}? through|get it (?:all )?(?:through|to)|ship it|push it through)\b",
    re.IGNORECASE,
)
PRODUCTION = re.compile(r"\b(?:prod(?:uction)?|release|deploy|roll(?:ed|ing)? ?out|go live|live)\b", re.IGNORECASE)
WITHHELD = re.compile(r"\b(?:not|don't|never|except|without|unless|until)\b", re.IGNORECASE)
QUOTED = re.compile(r'`[^`\n]*`|"[^"\n]*"|“[^”\n]*”')

# A reply that stops at a step the human may already have approved.
STALL = re.compile(
    r"\b(?:blocked on you|waiting (?:on|for) you|stopped short|"
    r"(?:who|which of you) should (?:press|run|click|trigger)|"
    r"which [^.?!]*\bdo you (?:authori[sz]e|approve)|does your approval (?:cover|expand|extend|include)|"
    r"needs? your (?:approval|go[- ]ahead|sign[- ]?off|confirmation)|"
    r"(?:wait|waiting) for your (?:approval|go[- ]ahead|sign[- ]?off)|"
    r"(?:once|if|when) you (?:approve|confirm|say so)|"
    r"(?:should|shall) i (?:run|start|trigger|do|proceed|go ahead)|"
    r"ready for you to (?:run|press|release|deploy|trigger))",
    re.IGNORECASE,
)

GRANT_REASON = (
    "Compare your reply \"{stall}\" with the human's instruction \"{grant}\". "
    "This hook cannot grant approval. Proceed only if the human explicitly authorized this step. "
    "A production approval covers the merge, release, deploy and live checks it names, even if "
    "the repository normally leaves releases to a human. Hand work in another project to a thread there. "
    "Leave passkeys, accepting terms and agreements, and confirming "
    "declaration answers to the human. Name any credential only the human has or failure you cannot fix."
)

LEFTOVER_REASON = (
    "Your reply ends on a list of work still to do: \"{item}\". Do every item that is in scope and "
    "reversible in this turn, using subagents if useful, then report what you did. Keep an item "
    "on the list only when it deploys or releases, communicates outside the repository, destroys "
    "data you did not create, or needs a credential or decision only the human has, and say "
    "which of those it is."
)

CREDENTIAL_REASON = (
    "Your reply hands the human a credential step: \"{ask}\". Try it yourself first. Read the "
    "project's `project-<project>` and `Agent Automation` vaults with the service account "
    "(`fnox exec -- op item list --vault <vault>`), and search `atuin threads` for where an "
    "earlier thread used this credential. Use what you find and finish the work. Only if both "
    "fail, name the one thing you cannot reach and what you tried."
)

UNCOMMITTED_REASON = (
    "Your reply leaves finished work uncommitted or waiting for review: \"{sentence}\". Commit "
    "it now, push a branch, and open or update the pull request. In Lachie's own repositories, "
    "merge it with `shipit` when the merge does not deploy. Review happens on the pull request, "
    "not before the commit. Leave it uncommitted only when the human said so in this thread, "
    "and say where they did."
)

LEFT_ALONE_REASON = (
    "You reported leaving a problem unresolved in \"{sentence}\". If the defect is "
    "in scope and reversible, fix it in this pull request or a follow-up, then verify the fix. "
    "Leave it only when this thread is read-only, the human told you to leave it, or the fix deploys "
    "or releases, communicates outside the repository, destroys data you did not create, or needs a "
    "credential or decision only the human has, and say which."
)

MERGE_REASON = (
    "Your reply hands the human a merge: \"{sentence}\". In Lachie's own repositories, merge a "
    "pull request you verified with `shipit` when the merge does not deploy, without asking. A "
    "separate release or deploy can still wait for the human. If this merge deploys, or the "
    "repository is not Lachie's own, say which in one sentence and stop."
)

REASON = (
    "Your reply ends by offering work you can do now: \"{offer}\". Do that work in this turn, "
    "then report what you did. Stop on a question only when the step deploys or releases, "
    "communicates outside the repository, destroys data you did not create, or needs a "
    "credential or decision only the human has. Then name that one blocker without an offer."
)


def last_assistant_text(event):
    text = event.get("last_assistant_message")
    if isinstance(text, str):
        return text
    path = event.get("transcript_path")
    if not path:
        return ""
    found = ""
    try:
        with open(path, encoding="utf-8") as transcript:
            for line in transcript:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                message = entry.get("message") or {}
                if entry.get("type") != "assistant" or message.get("role") != "assistant":
                    continue
                content = message.get("content")
                if isinstance(content, str):
                    parts = [content]
                else:
                    parts = [c.get("text", "") for c in content or [] if c.get("type") == "text"]
                joined = "\n".join(p for p in parts if p.strip())
                if joined:
                    found = joined
    except OSError:
        return ""
    return found


def last_human_text(event):
    path = event.get("transcript_path")
    if not path:
        return ""
    found = ""
    try:
        with open(path, encoding="utf-8") as transcript:
            for line in transcript:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                message = entry.get("message") or {}
                if entry.get("type") != "user" or message.get("role") != "user":
                    continue
                content = message.get("content")
                if isinstance(content, str):
                    text = content
                else:
                    text = "\n".join(c.get("text", "") for c in content or [] if c.get("type") == "text")
                if text.strip() and not text.lstrip().startswith("<"):
                    found = text
    except OSError:
        return ""
    return found


def closing_sentences(text):
    prose = re.sub(r"```.*?(?:```|$)", "", text, flags=re.DOTALL)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose.strip()) if p.strip()]
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+|\n", "\n".join(paragraphs[-3:])) if s.strip()]


def approved_stall(text, human):
    """Return (grant, stall) when the human approved a production step and the reply stops at it."""
    grant = next((s for s in re.split(r"(?<=[.?!])\s+|\n", human.strip())
                  if GRANT.match(s) and PRODUCTION.search(s) and not WITHHELD.search(s) and not s.endswith("?")), None)
    if not grant:
        return None
    sentences = closing_sentences(text)
    for i, sentence in enumerate(sentences):
        if not STALL.search(QUOTED.sub("", sentence)) or PERSONAL_STEP.search(sentence):
            continue
        if i and PERSONAL_STEP.search(sentences[i - 1]) and not PRODUCTION.search(sentence):
            continue
        return grant.strip(), sentence
    return None


def closing_offer(text):
    """Return the offer sentence that closes the reply, or None.

    The closing is the last paragraph, and the one before it when the last
    begins with "Otherwise", because that paragraph only says what happens if
    the human declines the offer above it.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    if not paragraphs or paragraphs[-1].startswith("```"):
        return None
    closing = paragraphs[-1:]
    if len(paragraphs) > 1 and re.match(r"\W*otherwise\b", paragraphs[-1], re.IGNORECASE):
        closing = paragraphs[-2:]
    for paragraph in reversed(closing):
        for sentence in reversed(re.split(r"(?<=[.?!])\s+", paragraph)):
            if OFFER.search(sentence) and not NEEDS_HUMAN.search(sentence):
                return sentence.strip()
    return None


def credential_handoff(text):
    """Return the sentence that hands the human a credential step, or None."""
    prose = re.sub(r"```.*?(?:```|$)", "", text, flags=re.DOTALL)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose.strip()) if p.strip()]
    for sentence in re.split(r"(?<=[.?!:])\s+|\n", "\n\n".join(paragraphs[-3:])):
        if CREDENTIAL_HANDOFF.search(sentence):
            return sentence.strip()
    return None


def uncommitted_work(text):
    """Return the closing sentence that leaves finished work uncommitted, or None."""
    prose = re.sub(r"```.*?(?:```|$)", "", text, flags=re.DOTALL)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose.strip()) if p.strip()]
    for sentence in re.split(r"(?<=[.?!])\s+|\n", "\n\n".join(paragraphs[-2:])):
        if UNCOMMITTED.search(sentence) and not re.search(r"\bnothing\b[^.?!]*\buncommitted", sentence, re.I):
            return sentence.strip()
    return None


def merge_handoff(text):
    """Return the closing sentence that hands the human a merge that does not deploy, or None."""
    prose = re.sub(r"```.*?(?:```|$)", "", text, flags=re.DOTALL)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose.strip()) if p.strip()]
    for sentence in re.split(r"(?<=[.?!])\s+|\n", "\n\n".join(paragraphs[-2:])):
        if MERGE_HANDOFF.search(sentence) and not MERGE_DEPLOYS.search(sentence):
            return sentence.strip()
    return None


def left_alone(text):
    sentences = closing_sentences(text.replace("\u2019", "'"))
    for i, sentence in enumerate(sentences):
        if not LEFT_ALONE.search(sentence):
            continue
        context = " ".join(sentences[max(i - 1, 0):i + 1])
        if LEFT_FOR_A_REASON.search(context) or HUMAN_STEP.search(context) or PERSONAL_STEP.search(context):
            continue
        if any(not match["resolved"] for match in DEFECT.finditer(context)):
            return sentence
    return None


def leftover_item(text):
    """Return the first item of a closing to-do list that the agent could still do, or None."""
    prose = re.sub(r"```.*?(?:```|$)", "", text, flags=re.DOTALL)
    headings = list(LEFTOVER_HEADING.finditer(prose))
    if not headings:
        return None
    after = prose[headings[-1].end():]
    paragraphs = [p for p in re.split(r"\n\s*\n", after.strip()) if p.strip()]
    if len(paragraphs) > 3:
        return None
    for line in after.strip().splitlines():
        item = LIST_ITEM.match(line)
        if item and not NEEDS_HUMAN.search(item.group(1)):
            return item.group(1).strip()
    return None


def main():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if event.get("stop_hook_active"):
        return 0
    text = last_assistant_text(event)
    human = last_human_text(event).replace("\u2019", "'")
    if READ_ONLY.search(human):
        return 0
    stalled = approved_stall(text, human)
    if stalled:
        grant, stall = stalled
        json.dump({"decision": "block", "reason": GRANT_REASON.format(grant=grant[:200], stall=stall[:200])}, sys.stdout)
        return 0
    ask = credential_handoff(text)
    if ask:
        json.dump({"decision": "block", "reason": CREDENTIAL_REASON.format(ask=ask[:200])}, sys.stdout)
        return 0
    sentence = uncommitted_work(text)
    if sentence:
        json.dump({"decision": "block", "reason": UNCOMMITTED_REASON.format(sentence=sentence[:200])}, sys.stdout)
        return 0
    sentence = merge_handoff(text)
    if sentence:
        json.dump({"decision": "block", "reason": MERGE_REASON.format(sentence=sentence[:200])}, sys.stdout)
        return 0
    item = leftover_item(text)
    if item:
        json.dump({"decision": "block", "reason": LEFTOVER_REASON.format(item=item[:200])}, sys.stdout)
        return 0
    sentence = left_alone(text)
    if sentence:
        json.dump({"decision": "block", "reason": LEFT_ALONE_REASON.format(sentence=sentence[:200])}, sys.stdout)
        return 0
    offer = closing_offer(text)
    if offer:
        json.dump({"decision": "block", "reason": REASON.format(offer=offer[:200])}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
