---
name: mistral-vibe
description: Delegate work to Mistral's Vibe CLI, a second coding agent that runs as its own process with its own context window, then report what it found or changed. Use for a question that spans a whole repository, for tracing a dependency or a control flow across many files, when a second model's reading of a problem would help, and above all after two failed attempts at the same fix. Use it for coding as well, such as implementing a plan file the main agent wrote, where the user asks for that. Triggers on "ask another model", "get a second opinion", "have Vibe look at this", "run vibe on this repo", "trace this across the codebase", "let Vibe implement this plan", "delegate this to Vibe", and "we have tried this twice already". Analysis runs read-only. A mode that edits files or runs commands runs only where the user asks for it in the current session.
compatibility: Requires the `vibe` CLI on PATH, plus credentials in `MISTRAL_API_KEY` or a login stored by `vibe --setup`.
metadata:
  version: "2026.8.24.1"
  skill-author: Willi Rath
  stability: experimental
---

# Mistral Vibe

Vibe is Mistral's terminal coding agent. It runs as a separate process with its
own context window, so it reads a whole repository without spending the host
agent's context. It also has no access to that context. Vibe knows what the
prompt and the repository tell it, and nothing about the conversation the
request came from.

This skill is experimental. Few runs have exercised it, and Vibe's CLI is still
moving. Check a flag against `vibe --help` where a run rejects it.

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

Every mode uses one skeleton. Only `--agent` and `--max-turns` change:

```bash
timeout 600 vibe --prompt "<task>" \
     --agent <mode> \
     --max-turns 8 \
     --trust \
     --output text \
     < /dev/null
```

Pass `--agent` on every invocation. Programmatic mode defaults it to
`auto-approve`, which edits files and runs shell commands without asking, so an
omitted flag delegates coding work by accident.

Keep `< /dev/null` in every form. Vibe treats a stdin that is not a terminal as
a source for the prompt and reads it until end of file. Stdin under a host
agent is an inherited pipe that never closes, so Vibe blocks before it starts
the task. The check tests whether stdin is a terminal, not whether `--prompt`
was supplied, so the redirect is needed even with a prompt on the command line.
The redirect closes stdin, the read returns empty, and Vibe uses `--prompt`.

`timeout` is the backstop. `--max-turns` bounds turns rather than wall-clock
time, and a stdin block produces no output at all. Without a timeout that block
looks the same as a slow run over a large repository.

## Modes

Three modes cover the work. Choose by what the task needs to change.

| Mode | Approves | Fits |
|---|---|---|
| `plan` | Nothing | Analysis, tracing, a second reading of a problem |
| `accept-edits` | File edits | A refactor or a mechanical edit with no command to run |
| `auto-approve` | Edits and shell commands | Implementing a plan file, running tests, iterating to green |

### plan

`--agent plan` reads and does not write. Use it wherever the task is a
question. A limit of 600 seconds and 8 turns suits most analysis. Raise the
turns to 15 for a sweep over a whole repository, and drop them to 3 for a
single-file question. Vibe takes minutes rather than seconds on a large
repository.

### accept-edits

`--agent accept-edits` approves file edits and asks about shell commands.
Programmatic mode has nobody to ask, so a shell step does not complete. Use it
for a refactor or a mechanical edit. Vibe changes the code and cannot run the
tests over it, so it may report a success it has not checked. Run the test
suite yourself afterwards.

### auto-approve

`--agent auto-approve` approves file edits and shell commands. It carries
delegated coding, such as implementing a plan file the host agent wrote,
running tests, installing a dependency, or iterating until something passes.
Raise `--max-turns` to 30 and `timeout` to 1800 seconds, because an
implement-and-verify loop spends most of its turns on the verification.

Run this mode only where the user has asked for it in the current session. A
request from an earlier session does not carry over. Do not switch to it on
your own initiative, not to work around a refused tool and not for speed. Ask
instead.

## Runs that write

Three steps apply to `accept-edits` and to `auto-approve`.

1. Check that the working tree is clean with `git status --porcelain`. A clean
   baseline is what makes the run revertable with `git reset --hard`. Report a
   dirty tree and let the user decide before running.
2. Read the resulting diff yourself. Vibe's account of what it changed is not
   evidence that it changed that.
3. Report the diff rather than a summary of it.

State these three points once, where the user seems not to have considered
them:

- Approval is per tool, not per path. Nothing confines an edit or a command to
  the working directory, and `--workdir` moves the starting point elsewhere.
- Vibe runs with the invoking user's privileges, shell, credentials, and
  network access. Mistral's own guidance reserves `auto-approve` for disposable
  environments and avoids it on a machine holding SSH keys, cloud credentials,
  or production access.
- What Vibe does depends on what it read in the repository, so the trust
  question covers the repository contents as well as the model. A third-party
  or freshly cloned repository deserves a flag, and the user's own code does
  not.

Do not repeat these points once the user has acknowledged them. A clean tree
and a reviewed diff are the working controls.

## Flags

- `--prompt` selects programmatic mode. Vibe runs one task without the
  interactive interface and exits.
- `--agent` selects the approval policy. See Modes above.
- `--max-turns` bounds the run in assistant turns.
- `--trust` grants folder trust for the one invocation. A project holding a
  `.vibe/` directory fails without it in a non-interactive run.
- `--output text` is readable. `--output json` returns every message at the
  end, and `--output streaming` returns newline-delimited JSON per message.
- `--max-price` stops the run between turns, once the accumulated session cost
  has already passed the limit. One turn can overshoot it. Vibe computes that
  cost from the `input_price` and `output_price` fields in the `[[models]]`
  blocks of `~/.vibe/config.toml`, which are local numbers that go stale when
  Mistral changes its prices. Treat the limit as a guard against a runaway
  loop, not as a budget.

Restricting the toolset is an alternative to `--agent plan`:

```bash
--enabled-tools read --enabled-tools grep
```

In programmatic mode `--enabled-tools` disables every tool it does not name.
The flag repeats, and it accepts exact names, glob patterns such as `bash*`,
and regular expressions behind an `re:` prefix.

Reach for it rarely. An allowlist has to name every tool the run turns out to
need, which means predicting the route Vibe takes through the repository. A
tool left out stops the run part-way, and the result arrives as an incomplete
answer rather than as an error about the allowlist. `--agent plan` restricts by
policy instead of by enumeration, so it needs no such prediction.

## The prompt

Vibe reads the project tree and the git status itself, so do not paste file
contents into the prompt. Give it one scoped task, and name the shape of the
result you want. Attach a specific file with `@path` where you have one.

A prompt that pays off:

> Trace how request authentication flows from the HTTP entrypoint to the
> database layer. List each hop as file:line with a one-line description. Flag
> any path that reaches the database without an authentication check.

A prompt that returns less:

> Look at the auth code and tell me if it is okay.

Vibe answers the second one too. The answer ranges over whatever it chose to
read, and checking it against the code costs as much as doing the work.

### Delegation from a plan file

Where the host agent has written a plan, point Vibe at the file instead of
restating it:

```bash
timeout 1800 vibe --prompt "Implement the plan in @dev/plans/pypi-fix.md. Work through its steps in order. Run the test suite after each step and fix what breaks. Stop and report where a step contradicts what you find in the code." \
     --agent auto-approve \
     --max-turns 30 \
     --trust \
     --output text \
     < /dev/null
```

The plan file carries the detail, so the prompt carries the procedure. The
instruction to stop on a contradiction is what keeps a stale plan from
producing a confident wrong implementation.

## The report

Report what Vibe returned first. Then separate what it verified against the
code from what it inferred. Where its conclusion contradicts something the
conversation had already settled, say so rather than choosing a side without
comment. A second model earns its cost through the disagreement.

Where Vibe returned nothing usable, say that. Do not present your own analysis
as its output.

Run the invocation in a sub-agent where the host offers one. The Vibe
transcript is long, and the host conversation needs the findings rather than
the transcript.

## Gotchas

- A run that produces no output and dies on the timeout has hit the stdin
  problem, not a credentials problem. Check the redirect before reporting an
  authentication fault. An authentication failure prints an error and exits
  non-zero.
