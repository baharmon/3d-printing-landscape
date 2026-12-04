#!/usr/bin/env python

"""
Splat Japanese maple point cloud for 3D printing
"""

__author__ = "Brendan Harmon"
__copyright__ = "Copyright 2026, Brendan Harmon"
__email__ =  "brendan.harmon@gmail.com"
__license__ = "MIT"
__version__ = "1.0.0"

# Import packages
import pathlib
import urllib.request
import numpy as np
import pyvista as pv
import pyvista_cad
import pymeshfix as mf

# Set mode
pv.set_jupyter_backend("static")

# Set paths
file = pathlib.Path("acer-palmatum")
root = pathlib.Path(__file__).parents[1].resolve()
clouds = root / "clouds"
clouds.mkdir(parents=True, exist_ok=True)
tree = clouds / "acer-palmatum-01.ply"
fern = clouds / "dryopteris-erythrosora-01.ply"
moss = clouds / "moss-02.ply"
images = root / "images"
images.mkdir(parents=True, exist_ok=True)
meshes = root / "meshes"
meshes.mkdir(parents=True, exist_ok=True)

# Download tree
if not tree.is_file():
    url = "https://zenodo.org/records/24763424/files/acer-palmatum-01.ply?download=1"
    try:
        urllib.request.urlretrieve(url, tree)
    except Exception as e:
        print(f"Error downloading file: {e}")

# Download fern
if not fern.is_file():
    url = "https://zenodo.org/records/24763424/files/dryopteris-erythrosora-01.ply?download=1"
    try:
        urllib.request.urlretrieve(url, fern)
    except Exception as e:
        print(f"Error downloading file: {e}")

# Download moss
if not moss.is_file():
    url = "https://zenodo.org/records/24763424/files/moss-02.ply?download=1"
    try:
        urllib.request.urlretrieve(url, moss)
    except Exception as e:
        print(f"Error downloading file: {e}")

# Import point clouds
t = pv.read(tree)
f = pv.read(fern)
m = pv.read(moss)

# Scale moss
m = m.scale(1.2, point=m.center)

# Set fern parameters
seed = 1
location = 0.0
scale = 0.25
size = 5
low = 0.5
high = 0.8

# Transform ferns
clouds = pv.PolyData()
rng = np.random.default_rng(seed)
x = rng.normal(location, scale, size)
y = rng.normal(location, scale, size)
z = np.zeros(size)
points = np.column_stack((x, y, z))
for point in points:
    cloud = f.translate(point)
    scale = rng.uniform(low, high)
    cloud = cloud.scale(scale, point=point)
    angle = np.radians(rng.uniform(0.0, 360.0))
    cloud = cloud.rotate_z(angle, point=cloud.center)
    clouds += cloud
f = clouds

# Merge point clouds
cloud = t + m + f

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
pl.camera.zoom(1.5)
pl.show(screenshot=screenshot)

# Interpolate ground
origin = [0, 0, 0]
normal = [0, 0, 1]
plane = pv.Plane(center=origin, direction=normal)
points = np.asarray(m.points)
vector = points - origin
distance = np.dot(vector, normal)
plane = points - np.outer(distance, normal)
zshift = -0.05
plane[:, 2] += zshift
parameters = np.linspace(0.0, 1.0, num=10)
base = pv.PolyData(points)
for p in parameters:
    interpolation = (1 - p) * points + p * plane
    interpolation = pv.PolyData(interpolation)
    base += interpolation
cloud = base + cloud

# Plot point cloud
res = 2
dimensions = 1000 * res
size = 3 * res
pl = pv.Plotter(
    off_screen=True,
    window_size=(dimensions, dimensions)
    )
pl.enable_eye_dome_lighting()
pl.add_points(
    cloud,
    render_points_as_spheres=True,
    point_size=size,
    color="lightgray",
    ambient=0.8,
    diffuse=0.8,
    )
pl.view_xz()
pl.camera.zoom(1.5)
pl.show()

# Splat point cloud
dimensions = (500, 500, 500)
volume = cloud.gaussian_splatting(
    radius=0.004,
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
factor = 50 # 1:20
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
pl.camera.zoom(1.5)
pl.show(screenshot=screenshot)

# Export mesh
export = meshes / file.with_suffix(".3mf")
mesh.cad.to_3mf(export, units="mm")