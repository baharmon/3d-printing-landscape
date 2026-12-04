#!/usr/bin/env python

"""
Quary point cloud
"""

__author__ = "Brendan Harmon"
__copyright__ = "Copyright 2026, Brendan Harmon"
__email__ = "brendan.harmon@gmail.com"
__license__ = "MIT"
__version__ = "1.0.0"

# Import modules
import pathlib
import pyvista as pv

# Callback
def callback(point):
  print(point)

# Set path
root = pathlib.Path(__file__).parents[1].resolve()
file = pathlib.Path("big-cypress.ply")
clouds = root / "clouds"
data = clouds / file

# Read
cloud = pv.read(data)

# Plot point cloud
pl = pv.Plotter(notebook=False, window_size=(2000, 2000))
pl.enable_eye_dome_lighting()
pl.add_points(
    cloud,
    rgb=True,
    render_points_as_spheres=True,
    point_size=6,
    ambient=0.7,
    diffuse=0.6,
    pickable=True
    )
pl.view_yz(negative=True)
pl.camera.zoom(1.45)
pl.enable_point_picking(callback=callback, left_clicking=True)
pl.show()