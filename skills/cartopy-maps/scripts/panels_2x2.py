"""Runnable 2x2 cartopy panel grid with per-panel colorbars.

The map extent is the single source of truth. No figsize arithmetic, no
draw -> measure -> rescale loop.

The axes are Mercator and the data is lon/lat, so the projection and the data
CRS are two different things. ``set_extent`` and every plotting call therefore
name the CRS the numbers are in, and the axes' data aspect comes from the
extent *after* projection.

Run with:

    uv run --with matplotlib --with cartopy --with numpy python panels_2x2.py

It writes ``panels_2x2.png`` into the working directory and prints, for each
panel, the rendered map height and colorbar height in display pixels. The
ratio must be exactly 1.000000.
"""

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

EXTENT = [-80.0, 0.0, 20.0, 65.0]  # lon0, lon1, lat0, lat1

MAP_PROJ = ccrs.Mercator()  # what the axes draw in
DATA_CRS = ccrs.PlateCarree()  # what the numbers are in


def main(out="panels_2x2.png"):
    lon = np.linspace(EXTENT[0], EXTENT[1], 161)
    lat = np.linspace(EXTENT[2], EXTENT[3], 91)
    LON, LAT = np.meshgrid(lon, lat)
    panels = [
        ("field A", np.sin(np.deg2rad(LON)) * np.cos(np.deg2rad(LAT)), "viridis"),
        ("field B", np.cos(np.deg2rad(2 * LON)) + 0.1 * LAT, "magma"),
        ("field C", np.hypot(LON + 40.0, LAT - 40.0), "cividis"),
        ("field D", np.sin(np.deg2rad(LON + LAT)), "coolwarm"),
    ]

    # Seed figsize only. Its aspect should roughly match
    # ncols * extent_aspect / nrows so no large gaps are left between rows.
    # Mercator stretches high latitudes, so this extent is squarer than its
    # 80x45 degree span suggests: the projected aspect is 1.22, not 1.78.
    # Measured on this figure, the gap between columns bottoms out at 76 px
    # from height 7.6 upward, while the gap between rows grows past it. That
    # makes 7.6 the knee, and it is found by trying three values, not by
    # solving for it.
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(10, 7.6),
        subplot_kw={"projection": MAP_PROJ},
        layout="constrained",
    )

    nrows, ncols = axes.shape
    for idx, (ax, (title, field, cmap)) in enumerate(zip(axes.flat, panels)):
        row, col = divmod(idx, ncols)
        # 1. The extent fixes the axes' data aspect. The extent is in lon/lat,
        #    so it names DATA_CRS; the aspect it fixes is the projected one.
        ax.set_extent(EXTENT, crs=DATA_CRS)
        pcm = ax.pcolormesh(
            lon, lat, field, transform=DATA_CRS, cmap=cmap, shading="auto"
        )
        # 3. Colorbar as an inset axes at axes-fraction height 1.0 == map height.
        cax = ax.inset_axes([1.02, 0.0, 0.035, 1.0])
        fig.colorbar(pcm, cax=cax)
        ax.add_feature(cfeature.LAND, facecolor="0.85")
        ax.add_feature(cfeature.COASTLINE, linewidth=0.5)
        # Gridlines labelled on the grid's outer edge only: longitudes along the
        # bottom row, latitudes down the left column. Labels on an interior edge
        # are the largest avoidable contributor to the gap between panels,
        # because they are drawn outside the axes and push the neighbour away.
        edges = []
        if row == nrows - 1:
            edges.append("bottom")
        if col == 0:
            edges.append("left")
        gl = ax.gridlines(
            crs=DATA_CRS,
            draw_labels=edges,
            linewidth=0.4,
            color="0.4",
            alpha=0.6,
            linestyle=":",
        )
        gl.xlocator = mticker.FixedLocator(np.arange(-80.0, 1.0, 20.0))
        gl.ylocator = mticker.FixedLocator(np.arange(20.0, 66.0, 15.0))
        gl.xlabel_style = {"size": 7}
        gl.ylabel_style = {"size": 7}
        ax.set_title(title)

    # 4. Crop the leftover outer whitespace.
    fig.savefig(out, dpi=150, bbox_inches="tight")

    # Self-check: colorbar height must equal map height exactly.
    fig.canvas.draw()
    for ax in axes.flat:
        a = ax.get_window_extent()
        c = ax.child_axes[0].get_window_extent()
        print(f"map h={a.height:8.3f}  cbar h={c.height:8.3f}  ratio={c.height / a.height:.6f}")


if __name__ == "__main__":
    main()
