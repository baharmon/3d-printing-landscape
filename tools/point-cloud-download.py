#!/usr/bin/env python

"""
Download point cloud
"""

__author__ = "Brendan Harmon"
__copyright__ = "Copyright 2026, Brendan Harmon"
__email__ =  "brendan.harmon@gmail.com"
__license__ = "MIT"
__version__ = "1.0.0"

# Import modules
import pathlib
import urllib.request

# Set paths
file = pathlib.Path("big-cypress.ply")
root = pathlib.Path(__file__).parents[1].resolve()
clouds = root / "clouds"
clouds.mkdir(parents=True, exist_ok=True)

# Download dataset
if not data.is_file():
    url = ""
    try:
        urllib.request.urlretrieve(url, data)
    except Exception as e:
        print(f"Error downloading file: {e}")