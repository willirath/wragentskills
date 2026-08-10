# Verified session transcript

Every claim in `SKILL.md` was checked by building a throwaway superproject and
submodule under `mktemp -d` and running the commands. Paths below are shortened
from a real `/private/var/folders/.../tmp.G4tzwQpKN5` scratch root to `$S`.
Nothing outward-facing was written: the only `gh` calls were reads
(`repo view`, `issue list`, `pr list`, `repo set-default --view`).

## Setup

```sh
S=$(mktemp -d)
export GIT_CONFIG_GLOBAL=$S/gitconfig      # isolate from the real ~/.gitconfig
git config --global user.email t@e.st
git config --global user.name Test
git config --global init.defaultBranch main
git config --global protocol.file.allow always   # needed for file:// submodules

mkdir -p $S/upstream && git -C $S/upstream init -q
echo "vendored lib" > $S/upstream/lib.py
git -C $S/upstream add -A && git -C $S/upstream commit -qm "upstream initial"
# -> d7b8f98 upstream initial

mkdir -p $S/super && git -C $S/super init -q
echo "# my project" > $S/super/README.md
git -C $S/super add -A && git -C $S/super commit -qm "super initial"
git -C $S/super submodule add -q $S/upstream vendor/upstream
git -C $S/super commit -qm "add submodule"
```

`.gitmodules` written by `submodule add`:

```
[submodule "vendor/upstream"]
	path = vendor/upstream
	url = /…/tmp.G4tzwQpKN5/upstream
```

The gitlink, mode `160000`, one SHA and no contents:

```
$ git -C $S/super ls-files -s vendor/upstream
160000 d7b8f9835be1dbca5a7739f1c8a9215a51fd8d70 0	vendor/upstream
```

## Orientation checks

```
$ cd $S/super
$ git rev-parse --show-toplevel
/…/tmp.G4tzwQpKN5/super
$ git rev-parse --show-superproject-working-tree
                                    # empty
$ git rev-parse --git-dir
.git

$ cd $S/super/vendor/upstream
$ git rev-parse --show-toplevel
/…/tmp.G4tzwQpKN5/super/vendor/upstream
$ git rev-parse --show-superproject-working-tree
/…/tmp.G4tzwQpKN5/super
$ git rev-parse --git-dir
/…/tmp.G4tzwQpKN5/super/.git/modules/vendor/upstream
$ cat .git
gitdir: ../../.git/modules/vendor/upstream
```

From a nested subdirectory `vendor/upstream/deep/nest`, both answers are
unchanged — `--show-toplevel` still names the submodule root and
`--show-superproject-working-tree` still names the superproject.

The guard from `SKILL.md`, in four places:

```
$ cat guard.sh
if ! top=$(git rev-parse --show-toplevel 2>/dev/null); then
  echo "STOP: not inside any git repository"
elif sup=$(git rev-parse --show-superproject-working-tree) && [ -n "$sup" ]; then
  echo "STOP: inside a submodule of $sup"
else
  echo "SAFE: top-level repo is $top"
fi

$ (cd $S/clone2                && sh guard.sh)
SAFE: top-level repo is /…/clone2
$ (cd $S/clone2/vendor/upstream && sh guard.sh)
STOP: inside a submodule of /…/clone2
$ (cd $S/notarepo               && sh guard.sh)
STOP: not inside any git repository
$ (cd $S/clone2/tools-vendored  && sh guard.sh)
SAFE: top-level repo is /…/clone2/tools-vendored     # the blind spot, below
```

The naive one-liner fails open outside a repository — `git rev-parse` writes to
stderr and prints nothing, so `test -z` succeeds:

```
$ cd $S/notarepo && test -z "$(git rev-parse --show-superproject-working-tree)" \
                     && echo "SAFE: superproject" || echo "STOP: inside submodule"
fatal: not a git repository (or any of the parent directories): .git
SAFE: superproject                  # wrong
```

### The blind spot: a plain nested clone

```
$ git clone -q $S/upstream $S/clone2/tools-vendored
$ cd $S/clone2/tools-vendored
$ git rev-parse --show-toplevel
/…/clone2/tools-vendored
$ git rev-parse --show-superproject-working-tree
                                    # empty — not a submodule, but not the superproject either
$ git -C $S/clone2 status --short
?? tools-vendored/
```

So `--show-superproject-working-tree` being empty is *not* proof you are in the
intended repository. Compare `--show-toplevel` against the intended root.

## Cloning

With submodule contents:

```
$ git clone -q --recurse-submodules $S/super $S/clone
$ cd $S/clone/vendor/upstream && git status -sb | head -1
## HEAD (no branch)
$ git symbolic-ref -q --short HEAD || echo DETACHED
DETACHED
$ git -C $S/clone submodule status
 d7b8f9835be1dbca5a7739f1c8a9215a51fd8d70 vendor/upstream (heads/main)
```

Without:

```
$ git clone -q $S/super $S/clone2
$ ls -A $S/clone2/vendor/upstream | wc -l
0                                   # empty directory
$ git -C $S/clone2 submodule status
-d7b8f9835be1dbca5a7739f1c8a9215a51fd8d70 vendor/upstream
                                    # leading '-' = not initialized
$ git -C $S/clone2 status --short
                                    # clean; the empty dir is not a change
$ git -C $S/clone2 submodule update --init --recursive
Submodule 'vendor/upstream' (…/upstream) registered for path 'vendor/upstream'
Cloning into '…/clone2/vendor/upstream'...
Submodule path 'vendor/upstream': checked out 'd7b8f98…'
$ cd $S/clone2/vendor/upstream && git status | head -1
HEAD detached at d7b8f98
```

Note `git submodule add` leaves the submodule **on a branch** (`## main…origin/main`),
while `clone --recurse-submodules` and `submodule update` leave it **detached**.

## Losing a commit in a submodule

```
$ cd $S/clone2/vendor/upstream && echo "hack" >> lib.py
$ git -C $S/clone2 status --short
 m vendor/upstream                  # lowercase m = dirty contents
$ git -C $S/clone2 submodule status
 d7b8f98… vendor/upstream (heads/main)

$ git add -A && git commit -qm "stray commit in submodule"
$ git -C $S/clone2 status --short
 M vendor/upstream                  # uppercase M = different commit
$ git -C $S/clone2 submodule status
+8b2ae68… vendor/upstream (heads/main-1-g8b2ae68)
$ git -C $S/clone2 diff --submodule
Submodule vendor/upstream d7b8f98..8b2ae68:
  > stray commit in submodule
```

Moving off the detached HEAD strands the commit:

```
$ git checkout -q d7b8f98 && git log --oneline -1
d7b8f98 upstream initial            # 8b2ae68 now belongs to no branch
$ git reflog | head -2
d7b8f98 HEAD@{0}: checkout: moving from 8b2ae68… to d7b8f98
8b2ae68 HEAD@{1}: commit: stray commit in submodule
$ git branch rescue 8b2ae68 && git branch -v
* (HEAD detached at d7b8f98) d7b8f98 upstream initial
  main                       d7b8f98 upstream initial
  rescue                     8b2ae68 stray commit in submodule
```

Undoing the unpushed commit **without** throwing away the rescue. Do the reset
from the detached HEAD that sits on the stray commit, never from the `rescue`
branch:

```
$ git checkout -q 8b2ae68            # detached, on the stray commit
$ git branch rescue 8b2ae68
$ git reset --soft HEAD~1
$ git status --short
M  lib.py                           # commit undone, changes preserved
$ git branch --contains 8b2ae68
  rescue                            # still reachable
```

The tempting variant destroys the rescue — verified:

```
$ git checkout -q rescue && git reset --soft HEAD~1
$ git branch -v
  main   d7b8f98 upstream initial
* rescue d7b8f98 upstream initial   # rescue moved back with HEAD
$ git branch --contains 8b2ae68
                                    # no branch contains it any more
```

Restoring the recorded state from the superproject. This is destructive: it
discarded the staged `M lib.py` as well as the commit, silently:

```
$ git -C $S/clone2 submodule update --force
Submodule path 'vendor/upstream': checked out 'd7b8f98…'
$ git status --short
                                    # clean — the staged change is gone
```

A single-file undo is the non-destructive option:

```
$ echo "junk" >> lib.py && git -C $S/clone2 status --short
 m vendor/upstream
$ git checkout -- lib.py && git status --short
                                    # clean
```

## `gh` targets the cwd's remote

The submodule's `origin` was set to `https://github.com/cli/cli.git` while the
superproject belonged to `willirath/wragentskills`. All reads:

```
$ cd $S/clone2/vendor/upstream
$ gh repo view --json nameWithOwner
{"nameWithOwner":"cli/cli"}
$ gh pr list --limit 1
14120  chore(deps): bump github.com/klauspost/compress from 1.19.1 to 1.19.2  OPEN
$ gh repo set-default --view
X No default remote repository has been set. …
```

`gh` reported the third-party project and listed its real pull requests, from a
directory inside the user's own repository.

Overrides, from that same directory:

```
$ gh issue list -R willirath/wragentskills --limit 2
3  OPEN  Style guide skill
2  OPEN  Git Submodule skill
$ GH_REPO=willirath/wragentskills gh issue list --limit 2
3  OPEN  Style guide skill
2  OPEN  Git Submodule skill
$ gh repo view willirath/wragentskills --json nameWithOwner
{"nameWithOwner":"willirath/wragentskills"}
```

Two exceptions worth remembering:

- `gh repo view --repo owner/name` → `unknown flag: --repo`. It takes the
  repository as a positional argument instead.
- `GH_REPO=willirath/wragentskills gh repo view --json nameWithOwner` still
  printed `{"nameWithOwner":"cli/cli"}` — `gh repo view` ignores `GH_REPO` and
  uses the cwd. It works for `gh issue` and `gh pr`.

Outside any git repository, `gh` fails rather than falling back:

```
$ cd $S && gh issue list --limit 1
failed to run git: fatal: not a git repository …
```

## Disabling push

```
$ git -C $S/clone2/vendor/upstream remote set-url --push origin DISABLED_no_push
$ git remote -v
origin	/…/upstream (fetch)
origin	DISABLED_no_push (push)
$ git push origin rescue
fatal: 'DISABLED_no_push' does not appear to be a git repository
fatal: Could not read from remote repository.
```

Fetches still work. `gh` is unaffected — it reads the fetch URL.

## Inventory helpers

```
$ git -C $S/clone2 submodule foreach --recursive 'echo "$displaypath -> $(git rev-parse --short HEAD)"'
Entering 'vendor/upstream'
vendor/upstream -> d7b8f98

$ git -C $S/clone2 config --file $S/clone2/.gitmodules --get-regexp '^submodule\.'
submodule.vendor/upstream.path vendor/upstream
submodule.vendor/upstream.url /…/upstream
```

## Removal

```
$ cd $S/clone
$ git submodule deinit -f -- vendor/upstream
Cleared directory 'vendor/upstream'
Submodule 'vendor/upstream' (…/upstream) unregistered for path 'vendor/upstream'
$ git rm -q -f vendor/upstream
$ rm -rf .git/modules/vendor/upstream
$ git status --short
M  .gitmodules
D  vendor/upstream
$ git commit -qm "remove submodule"
$ git show --stat --oneline HEAD
df292cb remove submodule
 .gitmodules     | 3 ---
 vendor/upstream | 1 -
$ git status --porcelain
                                    # working tree clean
$ ls -la .gitmodules
-rw-r--r--  … 0 … .gitmodules         # left behind, empty and still tracked
$ git config --get-regexp '^submodule\.'
submodule.active .                    # harmless leftover in .git/config
$ ls -A .git/modules; ls -A vendor
vendor                                # empty parent dirs remain, untracked
```

Follow with `git rm .gitmodules` when it was the last submodule.

## `.git/modules/<name>` is keyed by name, not path

```
$ git -C $S/super2 submodule add -q --name customname $S/upstream vendor/upstream
$ cat $S/super2/.gitmodules
[submodule "customname"]
	path = vendor/upstream
	url = /…/upstream
$ cat $S/super2/vendor/upstream/.git
gitdir: ../../.git/modules/customname
$ ls -A $S/super2/.git/modules
customname
```

So `rm -rf .git/modules/<path>` is wrong whenever `--name` was used; read the
submodule's `.git` pointer file first. Leaving the stale dir behind blocks a
later re-add under the same name:

```
$ git submodule add --name customname $S/upstream vendor/upstream
fatal: A git directory for 'customname' is found locally with remote(s):
  origin	/…/upstream
… use the '--force' option … or … choose another name with the '--name' option.
```

## Versions

Checked with `git version 2.39.5 (Apple Git-154)` and `gh version 2.96.0`.
Flag existence confirmed from `git submodule add -h`, `git submodule update -h`,
`git submodule deinit -h`, `gh pr create -h`, `gh issue list -h`,
`gh repo view -h`, `gh repo set-default -h`.
