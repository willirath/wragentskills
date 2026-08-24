---
name: mistral-vibe
description: Delegate a codebase question to Mistral's Vibe CLI, a second coding agent that runs as its own process with its own context window, then report what it found. Use when a question spans a whole repository, when tracing a dependency or a control flow across many files, when a second model's reading of a problem would help, and above all after two failed attempts at the same fix. Triggers on "ask another model", "get a second opinion", "have Vibe look at this", "run vibe on this repo", "trace this across the codebase", and "we have tried this twice already". Read-only by default. A write mode runs only when the user asks for one in the current session.
compatibility: Requires the `vibe` CLI on PATH, plus credentials in `MISTRAL_API_KEY` or a login stored by `vibe --setup`.
metadata:
  version: "2026.8.24.1"
  skill-author: Willi Rath
---

# Mistral Vibe

Vibe is Mistral's terminal coding agent. It runs as a separate process with its
own context window, so it reads a whole repository without spending the host
agent's context. This skill covers one programmatic invocation of the `vibe`
CLI from a shell command, and the reporting of its result.

Two facts about that invocation defeat a reasonable guess. Programmatic mode
approves every tool call by default, and Vibe blocks on stdin before it starts
the task unless stdin is closed.

## Preconditions

Check the CLI before the first invocation of a session:

```bash
command -v vibe || echo "vibe not installed"
```

Report a missing CLI and stop. Do not install it.

Vibe needs credentials, either `MISTRAL_API_KEY` in the environment or a login
stored by `vibe --setup`. Report an authentication failure and stop. Do not
prompt for a key and do not write one.

Never probe by running `vibe` bare or with a guessed flag. A bare `vibe` opens
the interactive terminal interface and blocks until something kills it, and an
unrecognised flag can reach the same place. `command -v` resolves the name
against PATH without running anything.

Skip this skill when the host agent is Vibe itself.

## The invocation

Use this form, which is read-only:

```bash
timeout 600 vibe --prompt "<task>" \
     --agent plan \
     --max-turns 8 \
     --trust \
     --output text \
     < /dev/null
```

Keep `< /dev/null` in every form. Vibe treats a stdin that is not a terminal as
a source for the prompt and reads it until end of file. Stdin under a host
agent is an inherited pipe that never closes, so Vibe blocks before it starts
the task. The check tests whether stdin is a terminal, not whether `--prompt`
was supplied, so the redirect is needed even with a prompt on the command line.
The redirect closes stdin, the read returns empty, and Vibe uses `--prompt`.

`timeout` is the backstop. `--max-turns` bounds turns rather than wall-clock
time, and a stdin block produces no output at all. Without a timeout that block
looks the same as a slow run over a large repository. A limit of 600 seconds
suits most analysis.

## Flags

- `--prompt` selects programmatic mode. Vibe runs one task without the
  interactive interface and exits.
- `--agent` selects the approval policy, and programmatic mode defaults it to
  `auto-approve`. That default edits files and runs shell commands without
  asking. Pass `--agent` on every invocation. Use `plan` unless the user has
  asked for a write mode in the current session.
- `--max-turns` bounds the run. 8 turns suit most analysis, 15 suit a sweep
  over a whole repository, and 3 suit a single-file question. Vibe takes
  minutes rather than seconds on a large repository.
- `--trust` grants folder trust for the one invocation. A project holding a
  `.vibe/` directory fails without it in a non-interactive run.
- `--output text` is readable. `--output json` returns every message at the
  end, and `--output streaming` returns newline-delimited JSON per message.
- `--max-price` takes its numbers from the configuration file, and those can be
  stale. Do not use it as a budget control, and treat any cost it reports as
  indicative.

Restricting the toolset is an alternative to `--agent plan`:

```bash
--enabled-tools read --enabled-tools grep
```

In programmatic mode `--enabled-tools` disables every tool it does not name.
The flag repeats, and it accepts exact names, glob patterns such as `bash*`,
and regular expressions behind an `re:` prefix. Confirm the tool names against
the Vibe documentation before relying on this form. The `plan` agent is the
better-documented route.

## Writing the prompt

Vibe reads the project tree and the git status itself, so do not paste file
contents into the prompt. Give it one scoped question, and name the shape of
the answer you want. Attach a specific file with `@path` where you have one.

A prompt that works:

> Trace how request authentication flows from the HTTP entrypoint to the
> database layer. List each hop as file:line with a one-line description. Flag
> any path that reaches the database without an authentication check.

A prompt that does not:

> Look at the auth code and tell me if it is okay.

## Reporting back

Report Vibe's findings first. Then separate what it verified against the code
from what it inferred. Where its conclusion contradicts something the
conversation had already settled, say so rather than choosing a side without
comment. A second model earns its cost through the disagreement.

Where Vibe returned nothing usable, say that. Do not present your own analysis
as its output.

Run the invocation in a sub-agent where the host offers one. The Vibe
transcript is long, and the host conversation needs the findings rather than
the transcript.

## Write modes

`--agent plan` is the default and stays the default. Run a write mode only
where the user has asked for that mode in the current session. Do not escalate
on your own initiative, not to work around a refused tool, not for speed, and
not because the user granted a write mode in an earlier session. Ask instead.

Keep `< /dev/null` and `timeout` as in the read-only form. Two further steps
apply in both write modes:

1. Check that the working tree is clean with `git status --porcelain`. A clean
   baseline is what makes the run revertable with `git reset --hard`. Report a
   dirty tree and let the user decide before running.
2. Report the resulting diff rather than a summary of it.

### accept-edits

`--agent accept-edits` approves file edits and asks about shell commands.
Programmatic mode has nobody to ask, so a shell step does not complete. The
mode suits a refactor or a mechanical edit. It does not suit work that needs
verification, because Vibe changes the code and cannot run the tests over it.
It may report a success it has not checked. Run the test suite yourself
afterwards.

### auto-approve

`--agent auto-approve` approves everything, shell commands included. It fits a
task that needs a shell, such as running tests, installing a dependency, or
iterating until something passes.

State these three points once, where the user seems not to have considered
them:

- Approval is per tool, not per path. Nothing confines an edit or a command to
  the working directory, and `--workdir` moves the starting point elsewhere.
- Vibe runs with the invoking user's privileges, shell, credentials, and
  network access. Mistral's own guidance reserves this mode for disposable
  environments and avoids it on a machine holding SSH keys, cloud credentials,
  or production access.
- What Vibe does depends on what it read in the repository, so the trust
  question covers the repository contents as well as the model. A third-party
  or freshly cloned repository deserves a flag, and the user's own code does
  not.

Do not repeat these points once the user has acknowledged them. A clean tree
and a reported diff are the working controls.

## Gotchas

- A run that produces no output and dies on the timeout has hit the stdin
  problem, not a credentials problem. Check the redirect before reporting an
  authentication fault. An authentication failure prints an error and exits
  non-zero.
- The flags above match the CLI as of August 2026. Check `vibe --help` where a
  flag is rejected, because the interface is still moving.
