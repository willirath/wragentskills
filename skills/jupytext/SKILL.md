---
name: jupytext
description: Create, update, sync, execute, lint, and debug jupytext-managed notebooks, keeping the `.py` (py:percent) as the authoritative source and treating the `.md` and `.ipynb` as generated. Use whenever a project pairs `.py`/`.md`/`.ipynb` files or carries a `jupytext.toml` or `[tool.jupytext]` config, including when the user says only "notebook" and never mentions jupytext. Triggers on "add a notebook for X", "this notebook fails at cell 4", "fix the notebook", "run black over the notebooks", "type-check the notebooks", "clear the notebook outputs", "why is the notebook diff so noisy", "regenerate the ipynb", "sync the notebooks", "run this notebook with papermill", "my cell tags disappeared", and on any request to create, edit, execute, or review notebook code in such a project.
compatibility: Requires jupytext on PATH. Executing notebooks additionally requires jupyter and a kernel for the project environment.
metadata:
  version: "1.0"
  skill-author: Willi Rath
  last-reviewed: "2026-08-10"
---

# Jupytext notebook workflow

Jupytext keeps each notebook in three paired forms:

- `foo.py` — the source of truth, written in
  [py:percent](https://jupytext.readthedocs.io/en/latest/formats-scripts.html#the-percent-format)
  format. It is plain Python, so `mypy`, `black`, `ruff`, and `pytest` all run
  on it directly.
- `foo.md` — the markdown rendering, generated from the `.py`, for readable
  diffs.
- `foo.ipynb` — the Jupyter format, generated from the `.py`, for execution. It
  is committed without cell outputs.

**Always edit the `.py`. Never edit the `.md` or the `.ipynb`.** Then sync.

## Reading the py:percent format

A `.py` file in py:percent looks like:

```python
# %% [markdown]
# # My notebook
#
# Some narrative — every line of a markdown cell starts with `# `.

# %%
import xarray as xr

ds = xr.open_dataset("input.nc")

# %% tags=["parameters"]
threshold = 1.0

# %%
ds.where(ds > threshold)
```

- `# %%` starts a code cell.
- `# %% [markdown]` starts a markdown cell; subsequent lines must each start
  with `# ` (or `#`).
- Cell tags go on the separator line: `# %% tags=["parameters"]`.

## Creating a new notebook

1. Write the `.py` file with py:percent cell markers and Python content only.
   Do not hand-write any YAML frontmatter: no `# ---\n# jupyter: ...\n# ---`
   block at the top of the file, no `kernelspec`, and no `jupytext:` metadata.
   Jupytext generates the frontmatter on first sync (step 2) and updates it on
   later syncs. Hand-written frontmatter ends up malformed or duplicated.

   Start the file directly with a cell marker:

   ```python
   # %% [markdown]
   # # My notebook
   #
   # Some narrative.

   # %%
   import xarray as xr
   ```

2. Pair the file: `jupytext --set-kernel KERNEL --set-formats
   py:percent,md,ipynb foo.py`. The command writes the YAML frontmatter as a
   comment block at the top of `foo.py` and creates the paired `foo.md` and
   `foo.ipynb`.

3. Sync (no execution): `jupytext --sync foo.py`

Check available kernels with `jupyter kernelspec list`. Common values:
`python3`, `conda-env-XXX-py`, or a custom name.

## Updating an existing notebook

Edit the `.py`, then sync:

```sh
jupytext --sync foo.py
```

The sync propagates the code from `.py` → `.md` and `.py` → `.ipynb` without
running any cells. Commit all three files.

Because the `.py` is plain Python, run linters and type-checkers on it
directly:

```sh
black foo.py
ruff check foo.py
mypy foo.py
```

If a tool rewrites the file (e.g. `black`), sync afterwards so `.md` and
`.ipynb` stay aligned.

## Executing a notebook locally

If you need to verify a notebook runs end-to-end before committing:

```sh
jupytext --sync --execute foo.py
jupyter nbconvert --clear-output --inplace foo.ipynb   # strip outputs
```

The clear-output step is mandatory before committing if the project keeps
committed notebooks code-only. Run long production jobs out-of-band, for
example from a SLURM job script that calls papermill, and write their outputs
to a separate path.

Run from the notebook's directory, because the notebook's relative paths
resolve against the working directory. Prefix with the project's environment
manager if needed (e.g. `pixi run`).

## Fixing a broken notebook

1. Read the `.py` to understand the code. Do not read the `.ipynb`, which may
   carry stale outputs or error markers from an earlier local execution.
2. Fix the code in the `.py`.
3. Delete the `.md` and `.ipynb`, then regenerate them from the `.py`:

```sh
rm foo.md foo.ipynb
jupytext --sync foo.py            # recreates .md and .ipynb from .py, no outputs
```

Deleting the derived files first stops stale artifacts (papermill error spans,
region markers, and leftover frontmatter) leaking back into the `.py` via sync.

## Using cell tags with papermill

Cell tags survive the `.py` ↔ `.ipynb` ↔ `.md` roundtrip only if the `.py` is
the newest of the three at sync time. If the `.ipynb` is newer, jupytext syncs
`.ipynb` → `.py` and may overwrite your tags. The `.ipynb` is newer after a
manual execution or a failed papermill run. To recover the tags, delete the
derived files and regenerate from the `.py`.

When using papermill for parameter injection (cluster runs, parameter sweeps),
sync from `.py` first:

```sh
jupytext --sync foo.py
papermill foo.ipynb /path/to/executed/foo_params.ipynb -p threshold 2.0
```

Write papermill output to a separate path. Overwriting the source `.ipynb`
leaves it newer than the `.py`, so the next `jupytext --sync` pulls the
rendered output back into the source.

## Choosing `.py` as the authority

The `.py` file is authoritative for three reasons:

1. **The agent can run it.** `python foo.py` executes the cells in order, which
   gives a fast sanity check without starting Jupyter.
2. **Standard Python tooling works.** `mypy`, `black`, `ruff`, `pytest`, and
   `isort` all read `.py`. None of them understand `.md` notebooks or `.ipynb`.
3. **Diffs are line-by-line Python.** Reviewing a `.py` is ordinary code
   review.

The project commits the `.md` as well, because markdown diffs read better for
narrative-heavy cells. It commits the `.ipynb` because Jupyter and papermill
consume that format directly.

## Avoiding common mistakes

- **Hand-written frontmatter.** Never write the `# ---\n# jupyter: ...\n# ---`
  block yourself. Jupytext writes it on first sync and updates it on later
  syncs.
- **Markdown cell continuation.** To produce a blank line *within* a markdown
  cell, use a single `#` on its own line. A fully blank line ends the cell.
- **Direct edits to `.md` or `.ipynb`.** If a notebook editor saves over the
  `.ipynb`, choose one of two recoveries. Accept the change by running
  `jupytext --sync`, which follows newest-wins, and treat the regenerated `.py`
  as the new source. Discard the change by deleting the derived files and
  regenerating from the `.py`.
- **`.ipynb` newer than `.py`.** Sync follows newest-wins. After papermill or a
  Jupyter save, the `.ipynb` is newer, so a plain `jupytext --sync` overwrites
  the `.py`. Run papermill into a separate output path.
