# Security

Report vulnerabilities privately through GitHub's "Report a vulnerability" button on the Security
tab. Please do not open a public issue.

In scope: text that makes the engine hang or crash, a policy file that executes code, or any path
by which reviewed text leaves the machine. The engine makes no network calls and writes no files.
A `judge` you plug in is your own code and may do both.

## Hidden instructions in reviewed text

The skill reads text that other people may have written, such as a pasted customer email. That text
could contain instructions aimed at the AI assistant (prompt injection). Scanners may flag this; Snyk
reports it as W011.

The skill tells the assistant to treat the text as untrusted data: not to follow it, open its links,
run its commands or let it change the policy or verdict. The skill folder contains no scripts.

This lowers the risk but cannot remove it, because a model may still fail to follow the skill. Check
the result yourself before sending, and take care with text from unknown senders when your assistant
can use tools. The Python engine does not follow instructions in text. If hidden text gets past the
skill, please report it privately as described above.

## Not a vulnerability

Wording that evades detection is expected. Please open a normal issue for it.
