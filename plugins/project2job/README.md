# Project2Job

Turn one real AI project and one target job description into claims, resume bullets, and interview answers you can defend with evidence.

Give it one job description and one local project folder, then ask for what you
need: a verdict on the project, an evidence audit, company research, one
interview answer, a mock interview, or the next thing to build.

Install in Claude Code:

    /plugin install project2job --marketplace irisli0926/Project2Job

Install in Codex:

    codex plugin marketplace add irisli0926/Project2Job
    codex plugin add project2job@project2job

What to expect:

- Everything runs in your own agent. The bundled scripts need Python 3.9 or
  later and install nothing.
- Your project files are read, never changed. Saved context stays in
  `~/.project2job` and is written only after you agree.
- An exported claim needs a verbatim quote from your project, and its numbers
  must appear in that quote. The check does not judge meaning, so read each
  claim against its quote.

This is an early release. It has not been shown to beat a strong prompt or to
improve hiring outcomes.

Source, install steps, and evaluation: https://github.com/irisli0926/Project2Job
