#!/usr/bin/env python3
"""Stop hook: keep working when a reply ends by offering reversible work, or by
handing the human a credential step the agent has not tried itself.

Claude Code and Codex both run this on Stop with the same JSON on stdin and
read the same `{"decision": "block", "reason": ...}` answer from stdout.
"""

import json
import re
import sys

OFFER = re.compile(
    r"\b(say the word|want me to|do you want me to|should i|shall i|would you like me to|"
    r"if you(?:'d| would)? like,? i(?:'ll| can| will)|let me know if you(?:'d| would)? (?:like|want)|"
    r"tell me (?:when|if) you want|i can also\b[^.?!]*\bif you)",
    re.IGNORECASE,
)

# An offer about one of these still needs the human, so the turn may end on it.
NEEDS_HUMAN = re.compile(
    r"\b(deploy|release|production|prod\b|publish|send|email|post\b|tweet|reply to|"
    r"force[- ]push|drop\b|wipe|credential|password|token|secret|sign[- ]?in|log[- ]?in|"
    r"pay|purchase|buy|billing|approve)",
    re.IGNORECASE,
)

# A reply that hands the human a credential step the agent can usually do itself.
CREDENTIAL_HANDOFF = re.compile(
    r"\b(permission (?:rule|setting)s?|allow (?:it|the \w+|this|that) in (?:claude code|the permission)|"
    r"paste (?:the|a|your|it)\b[^.?!]*\b(?:token|key|secret|credential)|"
    r"(?:run|deploy|do) (?:it|this|that) yourself|with any [^.?!]*\btoken\b)",
    re.IGNORECASE,
)

CREDENTIAL_REASON = (
    "Your reply hands the human a credential step: \"{ask}\". Try it yourself first. Read the "
    "project's `project-<project>` and `Agent Automation` vaults with the service account "
    "(`fnox exec -- op item list --vault <vault>`), and search `atuin threads` for where an "
    "earlier thread used this credential. Use what you find and finish the work. Only if both "
    "fail, name the one thing you cannot reach and what you tried."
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


def closing_offer(text):
    """Return the offer sentence that closes the reply, or None."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    if not paragraphs:
        return None
    last = paragraphs[-1]
    if last.startswith("```"):
        return None
    sentences = re.split(r"(?<=[.?!])\s+", last)
    for sentence in reversed(sentences[-2:]):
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


def main():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if event.get("stop_hook_active"):
        return 0
    text = last_assistant_text(event)
    ask = credential_handoff(text)
    if ask:
        json.dump({"decision": "block", "reason": CREDENTIAL_REASON.format(ask=ask[:200])}, sys.stdout)
        return 0
    offer = closing_offer(text)
    if offer:
        json.dump({"decision": "block", "reason": REASON.format(offer=offer[:200])}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
