#!/usr/bin/env python

"""
Interpolate base for point cloud
"""

__author__ = "Brendan Harmon"
__copyright__ = "Copyright 2026, Brendan Harmon"
__email__ =  "brendan.harmon@gmail.com"
__license__ = "MIT"
__version__ = "1.0.0"

# Import modules
import pathlib
import pyvista as pv

# Set path
root = pathlib.Path(__file__).parents[1].resolve()
file = pathlib.Path("platanus-occidentalis-01.ply")
clouds = root / "clouds"
data = clouds / file

# Read
cloud = pv.read(data)
print(cloud.n_points)

# Set tolerance
tolerance = 0.001

# Subsampling
cloud.clean(
    point_merging=True,
    merge_tol=tolerance,
    lines_to_points=False,
    polys_to_lines=False,
    strips_to_polys=False,
    inplace=True,
    absolute=False,
    progress_bar=True,
)
print(cloud.n_points)

# Plot
pv.set_plot_theme("document")
pl = pv.Plotter(notebook=False, window_size=(2000, 2000))
pl.enable_eye_dome_lighting()
pl.add_points(
    cloud,
    scalars=cloud.points[:, 2],
    render_points_as_spheres=True,
    point_size=6,
    show_scalar_bar=False,
    ambient=0.6,
    diffuse=0.8,
    )
pl.view_yz(negative=True)
pl.camera.zoom(1.25)
pl.show()