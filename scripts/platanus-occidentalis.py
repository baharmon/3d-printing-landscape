#!/usr/bin/env python

"""
Splat Platanus occidentalis point cloud for 3D printing
"""

__author__ = "Brendan Harmon"
__copyright__ = "Copyright 2026, Brendan Harmon"
__email__ =  "brendan.harmon@gmail.com"
__license__ = "MIT"
__version__ = "1.0.0"

# Import modules
import pathlib
import urllib.request
import numpy as np
import pyvista as pv
import pyvista_cad
import pymeshfix as mf

# Set mode
pv.set_jupyter_backend("static")

# Set paths
file = pathlib.Path("platanus-occidentalis")
root = pathlib.Path(__file__).parents[1].resolve()
clouds = root / "clouds"
clouds.mkdir(parents=True, exist_ok=True)
tree = clouds / "platanus-occidentalis-01.ply"
fern = clouds / "dryopteris-erythrosora-01.ply"
mulch = clouds / "mulch-01.ply"
meshes = root / "meshes"
meshes.mkdir(parents=True, exist_ok=True)
images = root / "images"
images.mkdir(parents=True, exist_ok=True)
# Download tree
if not tree.is_file():
    url = "https://zenodo.org/records/24763424/files/platanus-occidentalis-01.ply?download=1"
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

# Download mulch
if not mulch.is_file():
    url = "https://zenodo.org/records/24763424/files/mulch-01.ply?download=1"
    try:
        urllib.request.urlretrieve(url, mulch)
    except Exception as e:
        print(f"Error downloading file: {e}")

# Import point clouds
t = pv.read(tree)
f = pv.read(fern)
m = pv.read(mulch)

# Plot point cloud
res = 2
dimensions = 1000 * res
size = 4 * res
screenshot = images / f"{file}-01.png"
pl = pv.Plotter(
    off_screen=True,
    window_size=(dimensions, dimensions)
    )
pl.enable_eye_dome_lighting()
pl.add_points(
    t,
    rgb=True,
    render_points_as_spheres=True,
    point_size=size,
    ambient=0.7,
    diffuse=0.6,
    )
pl.view_yz(negative=True)
pl.camera.zoom(1.25)
pl.show(screenshot=screenshot)

# Set point cloud tolerance
tolerance = 0.006

# Model base
b = pv.Cylinder(
    center=(0, 0, -0.1),
    direction=(0, 0, 1),
    radius=4,
    height=0.2,
    capping=True
    )
b = b.voxelize(spacing=0.01)
b = pv.PolyData(b.points)

# Set mulch parameters
seed = 1
spread = 4.0
count = 50
low = 1.0
high = 2.0
zshift = 0.1

# Subsample mulch
m.clean(
    point_merging=True,
    merge_tol=tolerance,
    lines_to_points=False,
    polys_to_lines=False,
    strips_to_polys=False,
    inplace=True,
    absolute=False,
    progress_bar=True,
)

# Subsample ferns
f.clean(
    point_merging=True,
    merge_tol=tolerance,
    lines_to_points=False,
    polys_to_lines=False,
    strips_to_polys=False,
    inplace=True,
    absolute=False,
    progress_bar=True,
)

# Transform mulch
clouds = pv.PolyData()
rng = np.random.default_rng(seed)
x = rng.uniform(-spread, spread, count)
y = rng.uniform(-spread, spread, count)
z = np.zeros(count)
z = z + zshift
points = np.column_stack((x, y, z))
for point in points:
    cloud = m.translate(point)
    scale = rng.uniform(low, high)
    cloud = cloud.scale(scale, point=point)
    angle = np.radians(rng.uniform(0.0, 360.0))
    cloud = cloud.rotate_z(angle, point=cloud.center)
    clouds += cloud
m = clouds

# Crop mulch
center = np.array([0.0, 0.0, 0.0])
radius = 4.0
distance = np.linalg.norm(m.points - center, axis=1)
mask = distance < radius
m = m.extract_points(mask)

# Set fern parameters
seed = 1
spread = 2.0
count = 12
low = 2.0
high = 4.0
center = np.array([0.0, 0.0, zshift])
inner = 0.25
radius = radius + 1

# Transform ferns
clouds = pv.PolyData()
rng = np.random.default_rng(seed)
x = rng.normal(0, spread, count)
y = rng.normal(0, spread, count)
z = np.zeros(count)
points = np.column_stack((x, y, z))
for point in points:
    cloud = f.translate(point)
    scale = rng.uniform(low, high)
    cloud = cloud.scale(scale, point=point)
    angle = rng.uniform(0.0, 360.0)
    cloud = cloud.rotate_z(angle, point=cloud.center)
    distance = np.linalg.norm(cloud.points - center, axis=1)
    mask = (distance > inner) & (distance < radius)
    if np.all(mask):
        clouds += cloud
f = clouds

# Merge point clouds
cloud = t + f + m + b

# Subsample point cloud
cloud.clean(
    tolerance=tolerance,
    remove_unused_points=False,
    progress_bar=True,
)
print(cloud.n_points)

# Plot point cloud
res = 2
dimensions = 1000 * res
size = 4 * res
pl = pv.Plotter(
    off_screen=True,
    window_size=(dimensions, dimensions)
    )
pl.enable_eye_dome_lighting()
pl.add_points(
    cloud,
    scalars=cloud.points[:, 2],
    render_points_as_spheres=True,
    show_scalar_bar=False,
    point_size=size,
    ambient=0.7,
    diffuse=0.6,
    )
pl.view_yz(negative=True)
pl.camera.zoom(1.25)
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
factor = 10 # 1:100
mesh = mesh.scale(factor)

# Clean mesh
mesh = mesh.clean()
mesh = mf.MeshFix(mesh)
mesh = mesh.mesh

# Plot mesh
res = 2
dimensions = 1000 * res
screenshot = images / f"{file}-02.png"
pl = pv.Plotter(
    off_screen=True,
    window_size=(dimensions, dimensions)
    )
pl.enable_ssao()
pl.add_mesh(mesh, color="white")
pl.view_yz(negative=True)
pl.camera.zoom(1.25)
pl.show(screenshot=screenshot)

# Save
export = meshes / f"{file}.3mf"
mesh.cad.to_3mf(export, units="mm")