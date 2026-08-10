# wragentskills

This repository holds personal [Agent Skills](https://agentskills.io), portable
across Claude Code, OpenAI Codex CLI, and Mistral Vibe. The skills under
`skills/` follow the open
[Agent Skills specification](https://agentskills.io/specification), so they
load in any compatible agent.

## Skills

| Skill | What it covers |
|---|---|
| [`cartopy-maps`](skills/cartopy-maps/) | Tight multi-panel cartopy layouts with colorbars that match the map height |
| [`git-submodules`](skills/git-submodules/) | Orienting before writes in a repo that contains submodules, including `gh` and `glab` |
| [`jupytext`](skills/jupytext/) | Paired `.py`/`.md`/`.ipynb` notebooks with the `.py` as the authoritative source |
| [`technical-prose`](skills/technical-prose/) | A numbered technical prose style guide derived from NASA KSC-DF-107 |
| [`zotero`](skills/zotero/) | Reading the local Zotero 7 library over its built-in HTTP API |

## Installation

**To use these skills, pick path 1 or 2.** Both fetch the repo from GitHub, and
both work without cloning anything. Path 3 is the Claude Code plugin
catalogue.

### 1. npx (any supported host)

```sh
npx skills add willirath/wragentskills
```

The command runs the [`skills`](https://www.npmjs.com/package/skills) CLI from
vercel-labs. It covers Claude Code, Codex, Cursor, Gemini CLI, and others, and
installs into the `~/.agents/skills/` convention on hosts that read it.

It takes no version flag. To reproduce an install it writes a
`skills-lock.json` and restores from it with `skills experimental_install`,
which is still marked experimental. Use `gh skill` below where you need a
pinned version today.

### 2. GitHub CLI (`gh skill`)

`gh skill` ships with GitHub CLI 2.90.0 and later, and is in preview:

```sh
gh skill install willirath/wragentskills --agent claude-code
gh skill install willirath/wragentskills --agent codex
gh skill install willirath/wragentskills --agent mistral-vibe

gh skill install willirath/wragentskills technical-prose      # one skill
gh skill install willirath/wragentskills --pin 2026.8.10.1  # pin a release
gh skill update --all
```

It resolves the install directory for each host, so the paths under "Skill
directories per agent" in [`CONTRIBUTING.md`](CONTRIBUTING.md) are reference
material rather than something to type. It discovers skills by the
`skills/*/SKILL.md` convention, which this repo already follows.

A command without `--pin` installs the latest release, not the current `main`.
Pass a commit SHA to `--pin` to install a state that no release covers.

Releases are dated, under the [CalVer](https://calver.org/) scheme
`YYYY.MM.DD.MICRO`. CalVer's `MM` and `DD` are the unpadded forms, so a release
cut on 9 August 2026 is `2026.8.9.1` rather than `2026.08.09.1`. Each skill
carries its own version under the same scheme, recording when that skill last
changed, so a skill's version is usually older than the release containing it.

The default scope is `project`, not user, so pass `--scope user` for a
machine-wide install. The default agent is `github-copilot` when the command
runs non-interactively.

### 3. Claude Code plugin marketplace

From inside Claude Code:

```
/plugin marketplace add willirath/wragentskills
/plugin install <skill-name>@wragentskills
```

The marketplace file lists each skill as its own plugin entry pointing at
`./skills/<skill-name>`. Register each new skill in that file, as described
under "Adding a new skill" in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Contributing

[`CONTRIBUTING.md`](CONTRIBUTING.md) is the guide for editing this repository.
It covers the repository layout, the local development setup, and the steps for
adding a skill. It also lists the portability constraints that keep a skill
loadable in all three harnesses, and the validation commands to run before
pushing.

## References

These documents define the format these skills follow:

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude Code: skills](https://code.claude.com/docs/en/skills)
- [Codex: build skills](https://learn.chatgpt.com/docs/build-skills)
- [Mistral Vibe: skills](https://docs.mistral.ai/vibe/code/cli/skills)
