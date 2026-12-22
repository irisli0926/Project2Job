# Changelog

## 0.1.0 — unreleased

First installable release.

- One plugin for Claude Code and Codex, with a router and six specialist Skills:
  brief, evidence audit, company research, interview answer, mock interview, and
  next build.
- Works on Python 3.9 or later with no packages to install.
- An exported claim needs a verbatim quote from the project, and its numbers must
  appear in that quote.
- A project file cannot rate its own evidence, and a run without analysis is
  reported as unfinished.

Known limits:

- The quote check does not judge meaning.
- No blind review or target-user pilot has been completed, and the Skill has not
  been shown to beat a strong prompt.
