# Contributing

This guide is for anyone editing the skills in this repository. Anyone who only
wants to install them needs [`README.md`](README.md) instead.

The skills under `skills/` follow the open
[Agent Skills specification](https://agentskills.io/specification) and use only
frontmatter fields the spec defines, so they load in any compatible agent.
Every skill carries `name`, `description`, and `metadata`, and the four skills
with an external prerequisite add `compatibility`.
`.claude-plugin/marketplace.json` layers Claude Code's plugin marketplace on
top without changing the skills themselves.

## Layout

```
wragentskills/
├── README.md
├── AGENTS.md                  # instructions for an agent editing this repo
├── CONTRIBUTING.md
├── .claude-plugin/
│   └── marketplace.json       # Claude Code marketplace manifest
├── skills/                    # Portable SKILL.md folders (agent-agnostic)
│   ├── cartopy-maps/
│   │   ├── SKILL.md
│   │   └── scripts/panels_2x2.py
│   ├── technical-prose/
│   │   ├── SKILL.md
│   │   └── references/        # style-guide.md, nasa-ksc-df-107.md
│   └── ...                    # one folder per skill; see the README table
├── install/
│   ├── claude.sh              # symlinks skills/* -> ~/.claude/skills/
│   ├── codex.sh               # symlinks skills/* -> ~/.agents/skills/
│   └── vibe.sh                # symlinks skills/* -> ~/.vibe/skills/
└── .gitignore
```

The tree shows two skills as examples of the shape. The README lists them all.

The spec reserves three subdirectory names: `scripts/` for executable code,
`references/` for documentation the agent reads on demand, and `assets/` for
templates and static resources. Put a runnable file in `scripts/`, not in
`references/`.

## Local development install

**Use this path only if you are editing the skills in this repo.** It installs
nothing from GitHub. It points an agent at a working tree you already have, so
it is the wrong choice for anyone who just wants to use the skills. The
`install/*.sh` scripts are a local development tool, not an installation route.

Both installers fetch the repository from GitHub first, and an agent then reads
that fetched copy rather than your clone. `gh skill install` copies the files
into the agent directory and injects source-tracking metadata into the
frontmatter. `npx skills add` symlinks into the agent directory by default, but
the link points at what it fetched, not at your working tree; `--copy` makes it
copy instead. Either way an edit in this repo reaches an installed skill only
after you reinstall. The scripts here link your working tree, so an edit takes
effect on the agent's next run. That edit-then-run loop is the whole reason
these scripts exist.

```sh
git clone https://github.com/willirath/wragentskills.git
cd wragentskills
./install/claude.sh   # -> ~/.claude/skills/<skill>
./install/codex.sh    # -> ~/.agents/skills/<skill>
./install/vibe.sh     # -> ~/.vibe/skills/<skill>
```

The scripts derive the repo root from their own location, so the repo can live
anywhere. They are POSIX `sh` and idempotent. Each script removes and recreates
an existing symlink, and it reports and skips a target that is a real
directory. They do not use `ln -sf` on its own, because `ln -sf` follows a link
that already points at a directory and creates the new link inside it.

## Skill directories per agent

The three harnesses read different directories, so you install a skill once per
harness. All three also read project-scoped directories, which ship a skill
with a repository instead of with your home directory.

| Agent | User scope | Project scope | Notes |
|---|---|---|---|
| Claude Code | `~/.claude/skills/<name>/SKILL.md` | `.claude/skills/` in the working directory and every parent up to the repo root, plus nested `.claude/skills/` below it | It also loads plugin skills, and it reloads a changed skill without a restart. |
| Codex CLI | `~/.agents/skills/<name>/SKILL.md` | `.agents/skills/` in the working directory, its parent, and the repo root | It also reads `/etc/codex/skills` for admins and the skills bundled with Codex. Its documentation says it follows symlinked skill folders. |
| Mistral Vibe | `~/.vibe/skills/<name>/SKILL.md` | `./.vibe/skills/` or `./.agents/skills/`, when the working directory is trusted | `skill_paths` in `config.toml` adds further directories, and `enabled_skills` and `disabled_skills` filter them. |

Only Codex documents symlink handling. On this machine, Claude Code resolves
the symlinks that `install/claude.sh` creates. Vibe is untested; if it ever
ignores them, copy the folders instead of linking.

## Adding a new skill

Follow the [agentskills.io
quickstart](https://agentskills.io/skill-creation/quickstart) and drop the
resulting folder into `skills/`. The minimum file looks like this:

```markdown
---
name: skill-slug
description: One sharp sentence describing what this skill does AND when it should trigger. Mention the keywords and task patterns the agent should match against, including phrasings a user would type without naming the domain.
compatibility: Only when the skill needs something the host may not have. Name it.
metadata:
  version: "YYYY.M.D.1"
  skill-author: Your Name
---

# Skill Title

Two or three sentences on the mechanism the agent would otherwise get wrong.

## <Procedure>

Imperative steps the agent should follow. Avoid client-specific tool names.
Reference supplementary files by a path relative to the skill root, and say
when to open them, e.g. "Read `references/api-cheatsheet.md` when the user
wants something the subcommands do not cover."

## Gotchas

- Environment-specific facts that defy a reasonable assumption.
```

The `name` field must match the parent directory name and may contain only
lowercase letters, digits, and single hyphens, up to 64 characters. It may not
start or end with a hyphen or contain `--`. The `description` is capped at 1024
characters. It carries the whole burden of triggering, so write it against the
[optimizing-descriptions
guidance](https://agentskills.io/skill-creation/optimizing-descriptions). The
guidance asks for imperative phrasing, user intent rather than implementation,
and an explicit list of the contexts where the skill applies.

Keep the whole frontmatter valid YAML. A plain unquoted scalar may not contain
a colon followed by a space, so write `reports a directory as modified` rather
than quoting a `modified: <dir>` message inside the description. Check it:

```sh
uv run --with pyyaml python -c 'import re,sys,yaml; yaml.safe_load(re.match(r"^---\n(.*?)\n---\n", open(sys.argv[1]).read(), re.S).group(1))' skills/<name>/SKILL.md
```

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
plugin definition, so the entry needs no `plugin.json`. `skills: ["./"]` points
at the plugin root, which here is the skill folder itself.

## Versioning

Every skill carries `metadata.version` in [CalVer](https://calver.org/), under
the scheme `YYYY.MM.DD.MICRO`:

```yaml
metadata:
  version: "2026.8.10.1"
  skill-author: Willi Rath
```

CalVer's `MM` and `DD` are the unpadded forms, so August is `8` and the ninth
is `9`. Write `2026.8.9.1`, not `2026.08.09.1`.

`MICRO` starts at `1` and counts releases within one day. Bump the version
whenever a skill's content changes, in the same pull request. Quote the value,
since `2026.8` alone would parse as a float.

## Releases

`gh skill install` resolves a version in this order: the latest tagged release,
then the default branch. A merge to `main` therefore reaches nobody until a
release covers it. Cut one after merging.

```sh
git checkout main && git pull --ff-only
tag=$(date +%Y.%-m.%-d).1        # e.g. 2026.8.9.1; add .2 for a second release that day
gh release create "$tag" --title "$tag" --notes "..."
```

Tags follow the same CalVer scheme as `metadata.version`,
`YYYY.MM.DD.MICRO`, without a `v` prefix. `MICRO` starts at `1` and counts
releases within one day.

A release tag and a skill's version answer different questions. The tag records
the state of the whole repository on a date. A skill's version records when
that skill last changed, so it stays put while releases move past it. Do not
bump a skill's version to match a release.

To install a state that no release covers, pin a commit SHA:
`gh skill install willirath/wragentskills --pin <sha>`.

## Portability constraints

To keep skills portable, keep `skills/<name>/SKILL.md` to the six frontmatter
fields the spec defines: `name`, `description`, `license`, `compatibility`,
`metadata`, and `allowed-tools`. This repo uses four of them. Every skill
carries `name`, `description`, and `metadata`, and a skill adds
`compatibility` when it needs something the host may not have. Nothing here
uses `license` or `allowed-tools`, and the entry below says why to leave
`allowed-tools` alone.

- **Keep frontmatter inside the spec.** Claude Code accepts a much longer list
  of its own fields, but they are Claude Code-only. That list covers
  `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`,
  `user-invocable`, `disallowed-tools`, `model`, `effort`, `context: fork`,
  `agent`, `background`, `hooks`, `paths`, `shell`. Codex CLI and Vibe document
  neither reading nor rejecting them.
- **Leave `allowed-tools` out, even though the spec defines it.** The spec
  marks it experimental. Claude Code treats it as a *grant*, pre-approving the
  listed tools for the turn that invokes the skill. Vibe documents it as a
  *restriction* on which tools the skill may call. The two harnesses give the
  same key opposite semantics. Both Claude Code and Vibe likewise honour
  `user-invocable`, which is still not in the spec.
- **Add no key outside the six the spec defines.** A validator rejects an
  unknown key rather than ignoring it. The reference validator fails on
  anything beyond the closed set of six top-level fields:

  ```
  $ uvx --from skills-ref agentskills validate ./skills/probe
  Validation failed for probe:
    - Unexpected fields in frontmatter: user-invocable. Only ['allowed-tools',
      'compatibility', 'description', 'license', 'metadata', 'name'] are allowed.
  ```

  This is a hard error, not a warning. Claude Code's own loader is lenient and
  accepts extra keys, so the mistake is easy to ship: it works locally and
  fails everywhere else. Anything beyond the six fields belongs under
  `metadata`, which takes arbitrary keys.
- **Write `metadata` as a block mapping, never inline JSON.** The reference
  validator parses frontmatter with `strictyaml`, which rejects flow mappings.
  A flow mapping fails the whole parse, so `name` and `description` become
  unreadable and the skill does not register at all.
- **Quote any `metadata` value that would parse as a number, boolean, or
  date.** Write `version: "2026.8.10.1"`. Unquoted, a two-segment value such as
  `1.0` becomes the float `1.0`.
- **Use no `$ARGUMENTS`, `$0`, `${CLAUDE_SKILL_DIR}`, or
  `${CLAUDE_PLUGIN_ROOT}` substitutions.** Only Claude Code expands them.
  Elsewhere they reach the model as literal text.
- **Use no `` !`shell command` `` dynamic injection.** It is a Claude Code body
  feature, and it does not function in claude.ai chat or through the API.
- **Keep Claude-only tool names such as `Bash`, `Read`, and `WebFetch` out of
  instruction bodies.** Describe the action ("run a shell command", "read the
  file"), not the harness's name for it.
- **Hardcode no `/mnt/skills/...` path and no other host-specific path.**
  Reference bundled files by a path relative to the skill root, one level deep,
  and say when to open them.
- **Keep `SKILL.md` under 500 lines and about 5,000 tokens.** Move detail into
  `references/`, as the spec's progressive disclosure recommendation asks.

Claude-specific extras such as hooks, MCP servers, and custom subagents belong
in a separate top-level `plugins/` directory, referenced only from
`marketplace.json`. Never put them inside `skills/`.

## Validation

`skills-ref` is the reference implementation from `anthropics/agentskills`. It
is the authority on what the spec accepts, ahead of any single harness:

```sh
for d in skills/*/; do uvx --from skills-ref agentskills validate "$d"; done
claude plugin validate .          # marketplace manifest, Claude Code only
```

Run both before pushing. The first catches portability breaks that Claude
Code's lenient loader hides. The second catches marketplace typos.

Neither reads `metadata`, whose values are free-form strings, so a template
copied without filling in its version passes both. Catch that separately:

```sh
grep -rn 'YYYY\.M\.D' skills/*/SKILL.md   # an unfilled template version
```

## References

These source documents cover skill authoring and Claude Code's plugin system:

- [Skill creation: best
  practices](https://agentskills.io/skill-creation/best-practices)
- [Skill creation: optimizing
  descriptions](https://agentskills.io/skill-creation/optimizing-descriptions)
- [Skill creation:
  quickstart](https://agentskills.io/skill-creation/quickstart)
- [Claude Code: plugins](https://code.claude.com/docs/en/plugins)
- [Claude Code: plugin
  marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- Reference skills repo: <https://github.com/anthropics/skills>
