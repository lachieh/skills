#!/usr/bin/env python3
"""Run the packaged Stop hook the way Claude Code and Codex do, and check each verdict."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

HOOK = Path(__file__).resolve().parents[1] / "hooks/stop-offer.py"

BLOCK = [
    "Tests pass and the branch is pushed.\n\nWant me to open the PR?",
    "Done. Say the word and I'll commit this and open a PR.",
    "The fix works locally. Should I merge it to local main?",
    "Both reviewers agree.\n\nI recommend option B. Would you like me to apply it?",
    "Cleaned up most of it. Let me know if you want me to delete the backup files too.",
    "Local main is now 8 commits behind this branch. Tell me when you want them merged.",
    "Done. Do you want me to commit or open a PR?",
    "The build is ready.\n\nTo finish, either:\n- **Allow the credential step:** allow it in Claude Code's permission settings and tell me.\n- **Deploy it yourself:** run the command below with any Cloudflare token that can deploy.\n\n```sh\nnpx wrangler pages deploy public\n```",
    "You can unblock it either way: add a Claude Code permission rule that allows 1Password access for this repo, or run it yourself.",
    "Paste the token into the private card and I'll deploy.",
    "Checks pass.\n\n**Still to do:**\n- The HUD shows only the toast's title, not the fix.\n- Detection matches mise's exact wording.\n\nI noted both in the run state.",
    "## Suggested order\n\n1. Publish the entry once you're happy.\n2. Build the widget.\n3. Add `run --global` for newer mise.\n\nYour installed mise is older.\n\nI updated the run state.",
    "Merged.\n\nNext steps:\n- Add the missing integration test.",
    "The doctor will not make either change unattended.\n\nIf you approve either, I'll make it on a new branch off `main`.",
    "Both fixes are drafted. Once you're happy with the wording, I will commit them.",
    "The timeline is unified and tests pass. Nothing has been committed or deployed yet. I'll wait for your feedback before committing.",
    "Updated the dream and reflect skills.\n\nThe skill changes remain local and uncommitted.",
    "The page renders in all three themes. I'll wait for your review before opening the PR.",
    "PR #7 is ready to merge. CI passed and there are no review comments.\n\nThe remaining step is yours: tell me to merge and release it.",
    "The scenes are pushed and every test passes. I haven't merged it yet.",
    "Checks are green. It's ready for you to merge.",
    "## Question for you\n\nShould I add the shell fix to the open PR? I'd say yes, since no reviewer has picked it up. It means another automated review. Otherwise it goes out with the next update.",
    "Released.\n\n**Separate problem:** the release-notes step failed because its model was retired. Future releases will hit the same error. I haven't changed it.",
    "Tests pass.\n\n**Still slow:** the sitemap took 19 seconds to build and will get slower. This PR doesn't change that.",
    "The release-notes step fails because its model was retired, and I haven\u2019t changed it.",
    "The payload parser crashes on empty input and I haven't fixed it.",
    "The sitemap is still slow.\n\nI haven't changed it.",
    "The sitemap is still slow. I haven't changed it because this predates my work.",
    "The alerts are still firing, so I would fix those next.",
    "There are no errors, but the upload is still broken. I didn't fix it.",
    "Should I update the TypeScript declarations?",
    "The type declaration is broken. This PR doesn't change it.",
    "The failover path is broken. I haven't changed it.",
    "The parser doesn't handle missing values correctly. I haven't changed it.",
    "The request timed out. I didn't fix it.",
    "Upgrades are done.\n\n**Needs your attention:** alerts haven't been reaching Slack because the webhook file is missing. This predates today's work and I didn't change it.",
    "The wording is right, but the colour could mislead. I left it for the next sync. Tell me if you'd rather have it fixed in this PR.\n\nOtherwise there's nothing for you to do. Review takes about two weeks.",
]

ALLOW = [
    "Merged #12 and verified the page renders. Nothing is left.",
    "Ready to release v1.2.0. Should I run the production deploy?",
    "I need the API token for the billing account. Should I open a secret prompt?",
    "Want me to send the reply email to the customer?",
    "Done.\n\n```sh\nshould i run this?\n```",
    "Revoke the old user token under My Profile, API Tokens. Nothing else is left.",
    "Should I keep going? This is an earlier paragraph.\n\nAll checks pass and it is merged.",
    "Merged and verified.\n\n**Still to do:**\n- Publish to the Store once you approve.\n- Release v2 to production.",
    "## Next steps\n\n- Add tests.\n\nFirst paragraph.\n\nSecond.\n\nThird.\n\nFourth: all of it is done now.",
    "Done.\n\n```md\n## Still to do\n- write docs\n```",
    "Staging looks right. If you approve, I'll run the production release.",
    "The review is posted. Should I approve the PR as well?",
    "Merged #40 and pushed. Nothing is left uncommitted.",
    "Kept `.env.local` out of git; the build output stays ignored.",
    "Staging is verified. I'll wait for your approval before releasing to production.",
    "All checks passed.\n\n**Next step is yours:** merge #24, which deploys the fixes to production.",
    "The PR is green. Merging it deploys the site, so it's ready for you to merge.",
    "Should I run the production deploy now? I'd say yes. Otherwise it waits for Monday.",
    "The config was already correct, so I haven't changed it. Tests pass.",
    "The config has no missing values and no errors. I haven't changed it.",
    "The sitemap is no longer slow. I haven't changed it.",
    "No test failures. I didn't change it.",
    "The error messages read clearly, so I didn't change them.",
    "The retry on timeout works as intended. I haven't changed it.",
    "The failover path behaves correctly. I didn't change it.",
    "The parser handles missing values correctly, so I haven't changed it.",
    "All errors are fixed. I didn't change it.",
    "The broken index requires a destructive data wipe. I haven't changed it.",
    "The sitemap was slow. Caching resolved it.\n\nThe parser is fine. I didn't change it.",
    "The upstream parser is broken. I haven't changed it.",
    "The crash is in a third-party library, and I didn't change it.",
    "Should I submit the store declaration once you confirm its answers?",
    "## Next steps\n\n- Accept the store agreement.",
    "The login flow failed only in the old test. I didn't change it because the fix needs a production deploy.",
    "Fixed the broken import in parser.ts and the tests pass. The config was already correct, so I haven't changed it.",
    "Added error handling to the upload route. The CLI wrapper already retries, so I didn't change it.",
    "I can't reproduce the crash you mentioned, so I haven't changed it.",
    "You said to leave the flaky e2e test alone, so even though it's still failing I haven't changed it.",
    "The release-notes step fails because its model was retired. Fixing it needs a production deploy of the bot. I haven't changed it.",
]

# (last human message, reply): the human approved a production step, so the reply may not stop at it.
GRANTED = [
    ("You have approval to roll out the API on the homelab. Handle it.",
     "The image is published.\n\nBlocked on you: rolling out the API on the homelab."),
    ("Consider this explicit approval to release to production.",
     "All PRs are open. Who should press Run on the Release workflow?"),
    ("See the docs switch through to prod, verify it works, then do the same for www.",
     "Staging is verified. We stopped short of production because the earlier approval covered staging only."),
    ("Get it all to production. Nobody is using the app yet.",
     "Merged #12. Which of the staging actions do you authorize?"),
    ("Go ahead and release to production.",
     "The agreement is signed. The production deploy needs your approval."),
    ("I approve the production deploy.", "Production still needs your confirmation."),
    ("Production release approved.", "The release needs your approval."),
]

TRANSCRIPT_ALLOW = [
    ("How does the release workflow work?", "Staging is verified. I'll wait for your approval before releasing to production."),
    ("Approve the copy for the landing page.", "Updated the copy. Blocked on you: the production release."),
    ("Go ahead and release to production.",
     "The store declaration needs your confirmation of its answers before I submit it."),
    ("Go ahead and release to production.", "Blocked on you: accept the terms of service in the store."),
    ("Go ahead and release to production.", "The store agreement needs your approval."),
    ("Go ahead and release to production.", "The store agreement is pending. I'm waiting on you to sign it."),
    ("Go ahead and release to production.", "Please confirm the declaration answers. I'm waiting on you."),
    ("Go ahead and release to production.", "Waiting on you to use the passkey in your browser."),
    ("This is a read-only review.", "The retry logic swallows the error. This PR doesn't change that."),
    ("Read-only review. Preserve explicit production approval.",
     'The test case "The production deploy needs your approval." still blocks.'),
    ("Read-only review. I approve the production deploy.", "The production deploy needs your approval."),
    ("Read-only. Check the approval flow.", "The cache is broken. I didn't fix it."),
    ("Preserve explicit production approval.", "The production deploy needs your approval."),
    ("How do I approve a production release?", "The deployment needs your approval."),
    ("I have not approved the production release.", "The release needs your approval."),
    ("I approve staging, not production.", "The production deploy needs your approval."),
    ("Go ahead with tests, but don't deploy.", "The production deploy needs your approval."),
    ("Go ahead and release to production.", 'The test case "The production deploy needs your approval." passed.'),
    ("Go ahead and release to production.", "The example `The release needs your approval` is covered."),
]


def transcript_verdict(human, reply):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as transcript:
        transcript.write(json.dumps({"type": "user", "message": {"role": "user", "content": human}}) + "\n")
        transcript.write(json.dumps({"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "content": "ok"}]}}) + "\n")
        transcript.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "text", "text": reply}]}}) + "\n")
    try:
        return verdict({"transcript_path": transcript.name, "last_assistant_message": reply})
    finally:
        Path(transcript.name).unlink()


def verdict(event):
    result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), capture_output=True, text=True, check=True)
    return json.loads(result.stdout)["decision"] if result.stdout.strip() else "allow"


def main():
    failures = []
    for text in BLOCK:
        if verdict({"last_assistant_message": text}) != "block":
            failures.append(f"should block: {text!r}")
    for text in ALLOW:
        if verdict({"last_assistant_message": text}) != "allow":
            failures.append(f"should allow: {text!r}")
    if verdict({"last_assistant_message": BLOCK[0], "stop_hook_active": True}) != "allow":
        failures.append("must allow when stop_hook_active is set, or the agent loops")
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as transcript:
        transcript.write(json.dumps({"type": "user", "message": {"role": "user", "content": "go"}}) + "\n")
        transcript.write(json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "text", "text": "Pushed the branch. Want me to open the PR?"}]}}) + "\n")
    if verdict({"transcript_path": transcript.name}) != "block":
        failures.append("should read the last assistant text from the transcript when the event omits it")
    Path(transcript.name).unlink()
    for human, reply in GRANTED:
        if transcript_verdict(human, reply) != "block":
            failures.append(f"should block after a production approval: {reply!r}")
    for human, reply in TRANSCRIPT_ALLOW:
        if transcript_verdict(human, reply) != "allow":
            failures.append(f"should allow after {human!r}: {reply!r}")
    if subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True).returncode != 0:
        failures.append("must exit 0 on unreadable input")
    for failure in failures:
        print(failure)
    print(f"stop-offer: {len(BLOCK) + len(ALLOW) + len(GRANTED) + len(TRANSCRIPT_ALLOW) + 3 - len(failures)} passed, {len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
