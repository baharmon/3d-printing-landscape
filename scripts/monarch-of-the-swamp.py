#!/usr/bin/env python

"""
Splat Monarch of the Swamp point cloud for 3D printing
"""

__author__ = "Brendan Harmon"
__copyright__ = "Copyright 2026, Brendan Harmon"
__email__ = "brendan.harmon@gmail.com"
__license__ = "MIT"
__version__ = "1.0.0"

# Import modules
import pathlib
import urllib.request
import pyvista as pv
import pyvista_cad
import pymeshfix as mf

# Set mode
pv.set_jupyter_backend("static")

# Set paths
file = pathlib.Path("monarch-of-the-swamp.ply")
root = pathlib.Path(__file__).parents[1].resolve()
clouds = root / "clouds"
clouds.mkdir(parents=True, exist_ok=True)
meshes = root / "meshes"
meshes.mkdir(parents=True, exist_ok=True)
images = root / "images"
images.mkdir(parents=True, exist_ok=True)
data = clouds / file

# Download dataset
if not data.is_file():
    url = "https://zenodo.org/records/24763424/files/monarch-of-the-swamp.ply?download=1"
    try:
        urllib.request.urlretrieve(url, data)
    except Exception as e:
        print(f"Error downloading file: {e}")

# Read point cloud
cloud = pv.read(data)

# Plot point cloud
res = 2
dimensions = 1000 * res
size = 3 * res
screenshot = images / f"{file.stem}-01.png"
pl = pv.Plotter(
    off_screen=True,
    window_size=(dimensions, dimensions)
    )
pl.enable_eye_dome_lighting()
pl.add_points(
    cloud,
    rgb=True,
    render_points_as_spheres=True,
    point_size=size,
    ambient=0.8,
    diffuse=0.8,
    )
pl.view_xz()
pl.camera.zoom(1.25)
pl.show(screenshot=screenshot)

# Model base
base = pv.Cylinder(
    center=(0.1, -0.7, -0.3),
    direction=(0, 0, 1),
    radius=7.25,
    height=0.4,
    capping=True
    )
base = base.voxelize(spacing=0.01)
base = pv.PolyData(base.points)
cloud = cloud + base

# Splat point cloud
dimensions = (500, 500, 500)
volume = cloud.gaussian_splatting(
    radius=0.002,
    dimensions=dimensions,
    progress_bar=True
    )
volume = volume.threshold(0.01)

# Extract mesh
mesh = volume.extract_surface(algorithm=None)
mesh.extract_largest(inplace=True)

# Smooth mesh
mesh = mesh.smooth_taubin(n_iter=50, pass_band=0.1)

# Scale mesh
factor = 8 # 1:125
mesh = mesh.scale(factor)

# Clean mesh
mesh = mesh.clean()
mesh = mf.MeshFix(mesh)
mesh = mesh.mesh

# Plot mesh
res = 2
dimensions = 1000 * res
screenshot = images / f"{file.stem}-02.png"
pl = pv.Plotter(
    off_screen=True,
    window_size=(dimensions, dimensions)
    )
pl.enable_ssao()
pl.add_mesh(mesh, color="white")
pl.view_xz()
pl.camera.zoom(1.25)
pl.show(screenshot=screenshot)

# Export mesh
export = meshes / file.with_suffix(".3mf")
mesh.cad.to_3mf(export, units="mm")