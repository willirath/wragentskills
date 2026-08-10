---
name: git-submodules
description: Work safely with git submodules — vendored or third-party code checked out inside another repository. Use when a repo contains `.gitmodules`, a `vendor/`, `external/`, `third_party/`, or `deps/` checkout, when `git status` reports a directory as modified with "(new commits)", when running `git submodule add/update/init/deinit` or `git clone --recurse-submodules`, and above all before any commit, push, or `gh` command (`gh issue`, `gh pr`, `gh repo`) issued from a directory that might belong to a submodule rather than to the user's own repository.
compatibility: Requires git 2.13+ on PATH. The `gh` guidance additionally requires the GitHub CLI.
metadata:
  version: "1.0"
  skill-author: Willi Rath
  last-reviewed: "2026-08-10"
---

# Git submodules

A submodule is a second, independent repository checked out inside a working
tree. Every git and `gh` command resolves its target from the current
directory, so the same command means different things in `super/` and in
`super/vendor/upstream/`. An agent that explores vendored code and then writes
without re-orienting commits to somebody else's repository. With `gh`, it files
an issue or opens a pull request against a real third-party project in public.

**The one rule: orient before every write.** Reads are free. Writes —
`commit`, `push`, `gh issue`, `gh pr`, `gh repo` — require knowing which
repository the current directory belongs to.

## Orientation

Two commands answer that question:

```sh
git rev-parse --show-toplevel                      # root of the repo cwd belongs to
git rev-parse --show-superproject-working-tree     # path if inside a submodule, empty if not
```

The second command is verified: it prints the superproject's path from anywhere
inside a submodule, including nested subdirectories. It prints nothing when you
are in the superproject itself.

Do not collapse that into `test -z "$(git rev-parse
--show-superproject-working-tree)"`. Outside any repository that command writes
its error to stderr and prints nothing on stdout, so the emptiness test reports
"safe" (verified). The guard has to check the toplevel first:

```sh
if ! top=$(git rev-parse --show-toplevel 2>/dev/null); then
  echo "STOP: not inside any git repository"
elif sup=$(git rev-parse --show-superproject-working-tree) && [ -n "$sup" ]; then
  echo "STOP: inside a submodule of $sup"
else
  echo "SAFE: top-level repo is $top"
fi
```

Even then, "SAFE" only means "not a submodule". The guard detects submodules
only. A plain clone dropped into the tree is untracked and has no `.gitmodules`
entry, so the guard reports SAFE (verified). In that case `--show-toplevel`
names the nested repo, not the one you meant. Always compare the printed
toplevel against the repository you intend to change. Run the superproject
check after that comparison, not instead of it.

Better still, do not `cd`: run every write with an explicit root,
`git -C /path/to/superproject <command>`. Reading inside the submodule needs no
`cd` either.

## `gh` and its target repository

`gh` picks its target repository from the remote of the current directory. It
does not warn you, and its writes are outward-facing and public.

Verified: a submodule had `origin` set to `github.com/cli/cli` inside a
superproject owned by the user. There, `gh repo view --json nameWithOwner`
answered `{"nameWithOwner":"cli/cli"}`, and `gh pr list` printed that project's
real open pull requests. A `gh pr create` or `gh issue comment` from that
directory reaches strangers.

Before any `gh` command that writes:

```sh
git remote -v                       # the ground truth gh reads
gh repo view --json nameWithOwner   # what gh actually resolved
gh repo set-default --view          # the configured default, if one is set
```

`gh repo set-default --view` prints `No default remote repository has been set`
in most repos — not an error, just `gh` falling back to `origin`. Treat
`git remote -v` plus `gh repo view --json nameWithOwner` as the real check.

Then force the target: `gh issue list -R owner/name`, `gh pr view 12 -R
owner/name`. `gh repo view` is the exception. It takes the repository as a
positional argument (`gh repo view owner/name`), rejects `--repo`, and ignores
the `GH_REPO` environment variable. `GH_REPO` does work for `gh issue` and `gh
pr`. Prefer the explicit flag or argument over the env var.

## Read-only posture

Treat a submodule as a library you are reading, not code you are editing.

- Read, grep, and run its files freely; that changes nothing.
- Do not `git add`, `commit`, `checkout`, `merge`, `rebase`, or `push` inside
  it.
- Do not run any `gh` command from inside it without `-R`.
- If a fix belongs upstream, stop and tell the user. Contributing upstream
  means a fork and a branch, and the decision is the user's.

To make read-only mechanical for a session, break the push path:

```sh
git -C vendor/upstream remote set-url --push origin DISABLED_no_push
```

Verified: `git push` then fails with
`fatal: 'DISABLED_no_push' does not appear to be a git repository` while
fetches still work. The push URL does not stop `gh`, which reads the fetch URL.
Only discipline and `-R` stop `gh`.

## Adding, cloning, updating

```sh
git submodule add https://github.com/owner/name.git vendor/name   # add
git commit -m "Vendor owner/name"

git clone --recurse-submodules <url>                              # clone with contents
git submodule update --init --recursive                           # fill in after a plain clone
```

`git submodule add` creates two separate records, and they can disagree:

- `.gitmodules` is a tracked file in the superproject mapping a submodule
  *name* to its `path` and `url`. The name usually equals the path but does not
  have to (`git submodule add --name` sets it). Read it without moving: `git -C
  <superproject> config --file .gitmodules --get-regexp '^submodule\.'`
- The **gitlink** is a tree entry of mode `160000` holding exactly one commit
  SHA. `git ls-files -s vendor/name` shows
  `160000 d7b8f98…  0  vendor/name`.

The superproject stores that SHA and nothing else — none of the submodule's
files are in its history. A collaborator who clones without
`--recurse-submodules` gets an empty directory (verified: zero entries)
until they run `git submodule update --init --recursive`. Anything you commit
inside the submodule but do not push is therefore unreachable for everyone
else.

`git submodule status` prefixes each line: `-` not initialized, a space for
"matches the recorded gitlink", `+` for "checked out at a different commit". In
the superproject's `git status --short`, ` m vendor/name` means uncommitted
file changes inside the submodule. ` M vendor/name` means the submodule sits on
a different commit than the one recorded.

## Detached HEAD

`git submodule update` and `git clone --recurse-submodules` check the submodule
out at the recorded SHA, leaving HEAD detached. Verified: `git status` reports
`HEAD detached at d7b8f98`, and `git symbolic-ref -q HEAD` exits non-zero.
`git submodule add` is the exception, because it leaves the submodule on a
branch. So "am I detached?" is not by itself a reliable submodule test.

A commit made on a detached HEAD belongs to no branch. Check out anything else,
and the commit is reachable only through the reflog until garbage collection
removes it without warning.

## Recovery when you are lost

Run these commands from wherever you are, before touching anything:

```sh
git rev-parse --show-toplevel
git rev-parse --show-superproject-working-tree
git remote -v
git status -sb
git log --oneline -3
```

Then:

1. **Superproject line empty, remote the user's repo** — you are in the right
   place. Proceed.
2. **Superproject line non-empty** — you are inside a submodule. Make no writes
   here. Re-issue the intended command with `git -C <that superproject path>`,
   and any `gh` command with `-R owner/name` for the user's repo.
3. **Uncommitted changes you did not intend** — `git checkout -- <file>` inside
   the submodule. Or restore the whole submodule to the recorded SHA from the
   superproject with `git submodule update --force`. That command is
   destructive: verified, it silently discards local commits, checkouts, and
   uncommitted working-tree and staged changes, with no stash and no prompt. Do
   step 4 first if anything in there might be worth keeping.
4. **A commit in the submodule, not yet pushed** — the commit is
   local and harmless, but rescue it before discarding, since a detached HEAD
   loses it. From the detached HEAD sitting on the stray commit, run
   `git branch rescue HEAD`, or `git branch rescue <sha>` with the SHA from
   `git reflog`. Then run `git reset --soft HEAD~1` to undo the commit while
   keeping its changes staged. Create the branch first and leave it alone.
   Verified: resetting *while on* the `rescue` branch moves the branch back
   too, and then no branch contains the commit. Confirm with
   `git branch --contains <sha>` before you move on, and report to the user
what was committed and where. 5. **A push or an outward-facing `gh` write
already made** — stop. Do not clean up by force-pushing or by deleting issues
or pull requests. Tell the user exactly which repository was touched and what
was created, and let them decide.

## Backing out a submodule

The directory under `.git/modules/` is keyed by the submodule's name, and that
name is not always its path. Read the stored git dir out of the submodule
before `deinit` clears it:

```sh
cat vendor/name/.git                      # -> gitdir: ../../.git/modules/<name>
git submodule deinit -f -- vendor/name    # unregister, clear the working dir
git rm -f vendor/name                     # drop the gitlink and the .gitmodules entry
rm -rf .git/modules/<name>                # drop the stored git dir
git commit -m "Remove vendor/name submodule"
```

Verified end to end: the commit removes both the gitlink and the `.gitmodules`
stanza, and the working tree is clean afterwards. Two harmless leftovers
remain. `.git/config` keeps a `submodule.active` line, and the now-empty parent
directories (`vendor/`, `.git/modules/...`) remain on disk untracked. If it was
the last submodule, `.gitmodules` is left behind as an empty tracked file —
`git rm .gitmodules` to finish the job.

Skipping any one of the four steps leaves a broken state. Without `deinit` the
config entry survives, and without `git rm` the gitlink stays in the index.
Without removing `.git/modules/<name>` the old git dir lingers, and a later
`submodule add` reusing that name refuses with
`fatal: A git directory for '<name>' is found locally` (verified). Pass
`--force` or pick another name to get past it.

## Gotchas

- **`cd` is stateful, your intent is not.** Prefer `git -C <root>` over
  `cd`-then-write. The write is where the mistake lands.
- **The prompt and the path are not evidence of where you are.** A directory
  named `vendor/` may be ordinary tracked content; a directory with no telling
  name may be a submodule. `git rev-parse` is the only authority.
- **`git add -A` in the superproject stages the gitlink, not the files.** It
  records "the submodule now points at SHA X". The recorded SHA may name a
commit that exists only on your disk.
- **`git diff --submodule` in the superproject shows what moved.** It prints
  `Submodule vendor/upstream d7b8f98..8b2ae68:` plus the commit subjects. Read
it before committing a gitlink change.
- **`git submodule foreach` inventories every submodule in one shot.** Run
  `git submodule foreach --recursive 'echo "$displaypath -> $(git rev-parse
--short HEAD)"'` to print each submodule and its checked-out commit.
- **Superproject and submodule branches are unrelated.** Switching branches in
  the superproject changes the recorded SHA but does not move the submodule
  checkout until you run `git submodule update`.
- **A destructive or outward-facing command is not an orientation test.** Use
  the read-only checks above; do not learn where you are from the fallout.

`references/verified-session.md` holds the full transcript behind every claim
here — the throwaway superproject, the detached-HEAD commit loss, the `gh`
misdirection, and the removal sequence, with real command output.
