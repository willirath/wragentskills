# wragentskills

Personal [Agent Skills](https://agentskills.io) repository, portable across
Claude Code, OpenAI Codex CLI, and Mistral Vibe.

The skills under `skills/` follow the open
[Agent Skills specification](https://agentskills.io/specification) and use
**only the spec's `name` and `description` frontmatter fields** so that they
work in any compatible agent. Claude Code's plugin marketplace is layered on
top via `.claude-plugin/marketplace.json` without changing the skills
themselves.

## Layout

```
wragentskills/
├── README.md
├── .claude-plugin/
│   └── marketplace.json   # Claude Code marketplace manifest
├── skills/                # Portable SKILL.md folders (agent-agnostic)
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── references/    # optional
│       ├── scripts/       # optional
│       └── assets/        # optional
├── install/
│   ├── claude.sh          # symlinks skills/* -> ~/.claude/skills/
│   ├── codex.sh           # symlinks skills/* -> ~/.agents/skills/
│   └── vibe.sh            # symlinks skills/* -> ~/.vibe/skills/
└── .gitignore
```

## Install

You can install in two ways. Both are non-destructive: the install scripts
symlink, and the marketplace path leaves the repo untouched.

### 1. Symlink scripts (any agent)

Clone the repo, then run the script for whichever agent(s) you use:

```sh
git clone https://github.com/willirath/wragentskills.git
cd wragentskills
./install/claude.sh   # -> ~/.claude/skills/<skill>
./install/codex.sh    # -> ~/.agents/skills/<skill>
./install/vibe.sh     # -> ~/.vibe/skills/<skill>
```

The scripts derive the repo root from their own location, so the repo can
live anywhere. They are POSIX `sh`, idempotent, and use `ln -sf` so re-running
them updates broken or missing links.

### 2. Claude Code plugin marketplace

From inside Claude Code:

```
/plugin marketplace add willirath/wragentskills
/plugin install <skill-name>@wragentskills
```

The marketplace file lists each skill as its own plugin entry pointing at
`./skills/<skill-name>`. Update `.claude-plugin/marketplace.json` whenever
you add a new skill.

## Adding a new skill

Follow the [agentskills.io quickstart](https://agentskills.io/skill-creation/quickstart)
and drop the resulting folder into `skills/`. Minimum:

```markdown
---
name: skill-slug
description: One sharp sentence describing what this skill does AND when it should trigger. Mention the keywords or task patterns the agent should match against. See https://agentskills.io/skill-creation/optimizing-descriptions
---

# Skill Title

## When to use this skill
Plain prose describing the trigger conditions for the agent.

## Instructions
Imperative steps the agent should follow. Avoid client-specific tool names.
Reference supplementary files in `references/` or `scripts/` as needed,
e.g. "Read `references/api-cheatsheet.md` before answering."
```

The `name` field must match the parent directory name and only contain
lowercase letters, digits, and single hyphens (max 64 chars). The
`description` should be specific enough to trigger reliably (the spec caps it
at 1024 characters).

After adding a skill folder, register it in the marketplace by appending an
entry to the `plugins` array in `.claude-plugin/marketplace.json`:

```json
{
  "name": "<skill-name>",
  "source": "./skills/<skill-name>",
  "description": "Same one-line description as in SKILL.md",
  "skills": ["./"],
  "strict": false
}
```

`strict: false` tells Claude Code that the marketplace entry is the entire
plugin definition (no `plugin.json` needed), and `skills: ["./"]` points at
the skill folder itself.

## What to avoid

To keep skills portable across agents, **do not** add Claude-, Codex-, or
Vibe-specific things into `skills/<name>/SKILL.md`:

- No Claude-specific frontmatter: `allowed-tools`, `disable-model-invocation`,
  `user-invocable`, `model`, `effort`, `context: fork`, `agent`, `hooks`,
  `paths`, `argument-hint`, `arguments`, `shell`.
- No `$ARGUMENTS` / `$0` / `${CLAUDE_SKILL_DIR}` substitutions.
- No `` !`shell command` `` dynamic injection.
- No Claude-only tool names (e.g. `Bash`, `Read`, `WebFetch`) in instruction
  bodies — describe the action ("run a shell command", "read the file"), not
  the harness's name for it.
- No hardcoded `/mnt/skills/...` paths or other host-specific paths.
- Keep `SKILL.md` under 500 lines / 5,000 tokens; move detail to
  `references/` (per the spec's progressive disclosure recommendation).

If we ever want to ship Claude-specific extras (hooks, MCP servers, custom
subagents), put them in a separate top-level `plugins/` directory referenced
only from `marketplace.json` — never inside `skills/`.

## References

Source documents that inform this layout:

- [Agent Skills specification](https://agentskills.io/specification)
- [Skill creation: best practices](https://agentskills.io/skill-creation/best-practices)
- [Skill creation: optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- [Skill creation: quickstart](https://agentskills.io/skill-creation/quickstart)
- [Claude Code: skills](https://code.claude.com/docs/en/skills)
- [Claude Code: plugins](https://code.claude.com/docs/en/plugins)
- [Claude Code: plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- [Codex CLI: skills](https://developers.openai.com/codex/skills)
- [Mistral Vibe: agents skills](https://docs.mistral.ai/mistral-vibe/agents-skills)
- Reference skills repo: <https://github.com/anthropics/skills>
