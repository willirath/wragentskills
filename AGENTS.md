# Agent instructions

This repository holds portable [Agent Skills](https://agentskills.io). Read
[`CONTRIBUTING.md`](CONTRIBUTING.md) before editing anything under `skills/`.
It carries the frontmatter rules, the portability constraints, and the
validation commands.

## Two CalVer versions, and they are not the same number

This repository dates two different things under the CalVer scheme
`YYYY.MM.DD.MICRO`. Read which one you are looking at before changing it.

**A skill's `metadata.version`** records when *that skill* last changed. It sits
in the frontmatter of `skills/<name>/SKILL.md`. Bump it in the same change that
edits the skill, and leave every other skill's version alone.

**A release tag** records when *the repository* last changed. It covers every
skill at once, whatever each one's own version says.

The two coincide only for a skill edited on the release date. A skill left
untouched for months keeps its old version while releases move past it, and
that gap is the point: it is the only signal saying how stale an individual
skill is. Never bump a skill's version to match a release tag.

CalVer's `MM` and `DD` are the unpadded forms, so 9 August 2026 is `2026.8.9`,
not `2026.08.09`. Quote the value in YAML, because `2026.8` alone parses as a
float.

## Before you finish

Run the reference validator over every skill you touched:

```sh
uvx --from skills-ref agentskills validate ./skills/<name>
```

Claude Code's loader accepts frontmatter keys the specification rejects, so a
skill can load locally and fail everywhere else. The validator is the authority.

## Prose

`skills/technical-prose/references/style-guide.md` governs the prose in this
repository, including this file. Apply it when writing a README, a design note,
a docstring, or a comment longer than one clause.
