---
name: cartopy-maps
description: Lay out multi-panel cartopy map figures tightly, with per-panel colorbars that exactly match the map height. Use when building a grid of cartopy/GeoAxes maps and fighting whitespace around or between panels, colorbars that overshoot the map, hand-computed figsize arithmetic, or a draw-measure-rescale loop — including phrasings like "cartopy subplots too much whitespace", "colorbar taller than the map", "2x2 map panels", "set_extent leaves gaps", "tight layout for GeoAxes".
compatibility: Requires Python with matplotlib and cartopy (which needs GEOS and PROJ). The bundled script runs standalone under `uv run --with matplotlib --with cartopy --with numpy`.
metadata:
  version: "2026.8.10.1"
  skill-author: Willi Rath
---

# Tight multi-panel cartopy layouts

A grid of cartopy maps behaves differently from a grid of ordinary axes. Once
`ax.set_extent(...)` is called, each axes has a fixed data aspect. It does not
stretch to fill its gridspec cell. Two artifacts follow:

1. **Whitespace.** The axes are smaller than their cells, so gaps appear around
   and between panels.
2. **Colorbar overshoot.** A colorbar sized against the cell, or against the
   figure, is taller than the fixed-aspect map inside it.

One chain of four steps fixes both. The map extent is its single source of
truth, so the chain needs no figsize arithmetic and no measuring of a rendered
figure.

## The chain

1. **`ax.set_extent([lon0, lon1, lat0, lat1], crs=proj)`.** The call fixes the
   axes' data aspect. It is the only place the recipe declares a shape.
2. **`layout="constrained"`.** The layout engine packs the fixed-aspect axes
   together with their decorations: titles, ticks, and colorbars.
3. **Colorbar as an inset axes at axes-fraction height `1.0`.**
   `ax.inset_axes([1.02, 0.0, 0.035, 1.0])` is positioned in *axes* coordinates.
   Its height is therefore the map height at any figure size, DPI, or extent.
4. **`fig.savefig(out, bbox_inches="tight")`.** The call crops the leftover
   outer whitespace. The seed `figsize` therefore need only be big enough
   rather than computed.

The code below is a fragment, not a runnable script. The surrounding code
supplies `plt`, `cfeature`, `proj`, `panels`, the extent bounds, and `out`.

```python
fig, axes = plt.subplots(
    2, 2, figsize=(10, 5),                  # seed only; bbox_inches crops it
    subplot_kw={"projection": proj}, layout="constrained",
)
for ax, (field, cmap) in zip(axes.flat, panels):
    ax.set_extent([lon0, lon1, lat0, lat1], crs=proj)     # 1
    pcm = ax.pcolormesh(lon, lat, field, transform=proj, cmap=cmap)
    cax = ax.inset_axes([1.02, 0.0, 0.035, 1.0])           # 3: cbar == map height
    fig.colorbar(pcm, cax=cax)
    ax.add_feature(cfeature.LAND)
    ax.add_feature(cfeature.COASTLINE)
fig.savefig(out, dpi=225, bbox_inches="tight")            # 4
```

A complete, runnable 2x2 version with a built-in height self-check is in
`scripts/panels_2x2.py`. Run it to confirm the recipe in the target environment
before applying it to real data, for example with
`uv run --with matplotlib --with cartopy --with numpy python panels_2x2.py`.
The script prints the rendered map and colorbar heights per panel.

## Anti-patterns this replaces

**Do not compute the figure size.** `figsize = f(aspect, ncols, nrows,
subplot_height)` has to guess how many fixed inches constrained_layout reserves
for titles, tick labels, and colorbar padding. That guess breaks whenever a
decoration is added or a font size changes.

**Do not run a draw -> measure -> rescale loop.** Rendering the figure, reading
back the axes height, scaling `figsize`, and repeating to a fixed point is only
necessary if you insist on an *exact* subplot height in inches.
constrained_layout's padding is in fixed inches, so the map's fraction of the
canvas shifts when the figure is resized. A single rescale therefore
overshoots, and the loop has to iterate. Dropping the exact-height requirement
removes the loop.

**Do not size the colorbar against the figure or the cell.**
`fig.colorbar(pcm, ax=ax)` under `layout="constrained"` sizes the colorbar
against the cell, not the fixed-aspect map. It therefore matches only when the
map fills its cell vertically, and overshoots by however much vertical slack
the cell has. The overshoot grows with the seed figsize, so the same code looks
correct at one figure size and wrong at another. That size dependence is the
defect, not any particular ratio.

The inset axes is the map height at every size, because axes-fraction `1.0` is
the map height by definition. `scripts/panels_2x2.py` prints the ratio for each
panel, so run it to see both behaviours on your own matplotlib and cartopy.

`constrained_layout` shrinks the parent axes to make room for a wide inset, but
the protection has a limit. Past some width the colorbar overruns the
neighbouring panel instead. Keep the bar to a few percent of the axes width.

## Choice of seed figsize

The seed is a guess, but not an arbitrary one. With a fixed aspect the panels
are usually width-limited. The panel height follows from the figure *width*
divided by `ncols`. Extra figure *height* becomes gap between rows, which
`bbox_inches="tight"` cannot crop because it trims only the outer margin.

Choose a seed whose aspect roughly matches `ncols * extent_aspect / nrows`,
where `extent_aspect` is the panel's rendered width/height ratio. Then leave it
alone.

Panel height rises with figure height only until the figure width limits it.
Past that point it stops, and further figure height turns into gap between the
rows. A seed near that turn is the tightest one available.

Gaps between *columns* behave differently, and labels dominate them. The
colorbar's own tick labels and the neighbouring panel's latitude labels each
claim more width than `constrained_layout`'s padding does. Both sit outside the
axes, so they push the panels apart rather than shrinking the maps.

Interior labels are the removable half. Label the grid's outer edge alone,
longitudes along the bottom row and latitudes down the left column, and the
interior latitude labels take their width with them. `scripts/panels_2x2.py`
does this, and the gotcha on gridline labels below gives the rule.

If in doubt, err slightly tall. A seed that is too tall shows a visible band
between rows, which one edit fixes. A seed that is too short compresses the
panels.

## Tradeoff of the chain

State this tradeoff to the user. The chain yields an approximate subplot
height, set by the seed figsize. It does not let you hit a precise inch value
such as "each map must be exactly 2.5 inches tall". A draw -> measure ->
rescale convergence loop remains the only way to do that.

For figures meant to be read, an approximate height without arithmetic is
enough. For a figure that must satisfy an exact journal column or panel
specification, keep the loop and accept its cost. Do not present the chain as
universal.

## Gotchas

- The chain is not cartopy-specific. It applies to any axes with a fixed
  aspect, including `ax.set_aspect("equal")` on ordinary axes. Cartopy makes
  fixed aspect the default.
- `[1.02, 0.0, 0.035, 1.0]` reads as: 2% of axes width to the right of the
  map, aligned to the map bottom, 3.5% of axes width wide, full map height.
  Widen the third entry for a chunkier bar; raise the first to leave room for
  right-hand tick labels.
- For a horizontal colorbar under the map, use
  `ax.inset_axes([0.0, -0.08, 1.0, 0.04])` and pass `orientation="horizontal"`.
  The same argument holds: axes-fraction width `1.0` is the map width exactly.
- For one shared colorbar across all panels, keep steps 1, 2, and 4 and use
  `fig.colorbar(pcm, ax=axes, ...)` instead. Matching a single bar to a grid of
  maps is a different problem, and the inset axes does not apply.
- The inset colorbar axes is a child of the map axes, so it moves with it. That
  parent-child relation keeps the result stable under a later `figsize` change,
  a different DPI, or a switch to `bbox_inches=None`.
- constrained_layout accounts for an inset only partially. It shrinks the
  parent axes as the bar widens, but that protection runs out, and a wide
  enough bar overruns the next column rather than shrinking the map further.
  A narrow bar stays clear. If you widen it or add long tick labels, check for
  a collision and raise the inset's x offset or the layout padding
  (`fig.get_layout_engine().set(w_pad=...)`).
- Gridline labels belong on the grid's outer edge, not on every panel. Build
  the list per panel and pass it to `ax.gridlines(draw_labels=...)`: `"bottom"`
  when the panel is in the last row, `"left"` when it is in the first column.
  Interior labels are drawn outside their axes, so they widen the gaps between
  panels without adding information.
- This skill states directions rather than measurements, because the pixel
  values depend on the matplotlib and cartopy versions, the figure DPI, and the
  decorations in use. Run `scripts/panels_2x2.py` for numbers from your own
  environment; it reports the height ratio per panel.
