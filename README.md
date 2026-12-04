[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

# 3D Printing Landscape

| Point cloud | Manifold mesh |
| ----------- | ------------- |
| ![Point cloud](images/gaillardia-aristata-01.webp) | ![Manifold mesh](images/gaillardia-aristata-02.webp) |

A collection of scripts and notebooks 
for 3D printing landscape released under the MIT license.
The scripts can be used to reproduce the examples in the paper
Dematerializing and Rematerializing Landscape. 
Each script will download the necessary point clouds
from this project's Zenodo [dataset](https://doi.org/10.5281/zenodo.24763424)
and generate a manifold mesh for 3D printing.
The prints were exhibited at
[VISAP 2026](https://visap.net/2026/exhibition.html).

## Setup

Create a Conda environment with the dependencies:

```bash
conda env create --file environment.yml
```

Or create a Pixi environment with the dependencies:

```bash
pixi install
```

## Usage

Activate the Conda environment and then run a notebook:

```bash
conda activate 3dp
jupyter lab notebooks/gaillardia-aristata.ipynb
```

Or activate the Pixi environment and then run a notebook:
```bash
pixi run jupyter lab notebooks/gaillardia-aristata.ipynb
```

## Structure

```
.
└── 3d-printing-landscape/
    ├── tools/
    │   └── *.py
    ├── clouds/
    │   └── *.ply
    ├── scripts/
    │   └── *.py
    ├── notebooks/
    │   └── *.ipynb
    ├── images/
    │   ├── *.png
    │   └── *.webp
    └── meshes/
        └── *.3mf
```

## License

This project is licensed under the MIT License.