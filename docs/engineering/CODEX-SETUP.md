# Codex setup and publication

Use a clean clone of DOOMSLIGHT-NSEC for coding. Review the settings, then
trust the project and its hooks in Codex. Put Python 3 on PATH as python.
Run the following once in that coding clone:

    git config --local core.hooksPath .githooks

Normal agent work stays local. The pre-push hook rejects pushes from the coding
clone. Explicit owner approval must name the repository, ref and commits for
each publication attempt. The owner (or a separate approved publisher) applies
only the approved commits in a separate publishing checkout, verifies the diff
and pushes there. No shared write credential, unattended publishing or standing
approval is supplied to the agent. Protect main with server-side rules where
available.

## Protecting secrets

Never place real dotenv files or credentials in the agent's checkout, injected
environment, or any directory readable by the agent. Keep runtime secrets in a
separate owner-controlled execution environment or secret store. In managed
Codex/Work deployments, configure administrator-enforced filesystem read
denials for secret-bearing paths and restrict network and GitHub write access.
Keep the tracked template accessible. Do not enable secrets by trusting a repo.

The gitignore rules prevent normal staging; they do not prevent reads. The
PreToolUse hook blocks common explicit references and write commands but does
not inspect file contents, catch all indirect access, or apply to every client.
Project rules are supplementary, depend on trust and sandbox context, and
cannot replace managed permissions or protected branches. Do not claim that
a repository file alone makes secrets unreadable.

References: [Codex hooks](https://learn.chatgpt.com/docs/hooks),
[command rules](https://learn.chatgpt.com/docs/agent-configuration/rules),
[managed configuration](https://learn.chatgpt.com/docs/config-file/config-reference).
