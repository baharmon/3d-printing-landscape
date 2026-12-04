#!/usr/bin/env python

"""
Model base for point cloud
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
file = pathlib.Path("platanus-occidentalis-01.ply")
directory = pathlib.Path("data")
root = pathlib.Path(__file__).parent.resolve()
data = root / directory / file

# Read
cloud = pv.read(data)

# Model base
base = pv.Cylinder(
    center=(0, 0, -0.1),
    direction=(0, 0, 1),
    radius=4,
    height=0.2,
    capping=True
    )
base = base.voxelize(spacing=0.05)
base = pv.PolyData(base.points)
cloud = cloud + base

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
pl.camera.zoom(1.5)
pl.show()