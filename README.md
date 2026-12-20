# gudhi64-cubical

A focused patch for **GUDHI 3.10.1** on 64-bit Linux. It builds CubicalComplex and PeriodicCubicalComplex under the separate Python name **gudhi64**, so an existing installation of **gudhi** can stay in place.

The patch addresses overflow during bitmap allocation, filtration sorting and Python cell-count reporting. The upstream algorithms, filtration convention and default coefficient field are unchanged.

[View the five-file patch](patches/gudhi-3.10.1-index64.patch) · [Pinned upstream source](https://github.com/GUDHI/gudhi-devel/tree/0e59e57118ebb8679b790cf195a836d161385fe4) · [Validation and limits](#validation-and-limits)

## Why a grid can overflow

A periodic cube with N top-dimensional cells per axis has (2N)³ cells when vertices, edges and faces are included. An ordinary cube has (2N + 1)³. On a platform with 32-bit int, a periodic 646³ grid already exceeds the signed index range. At 1080³ the periodic complex contains 10,077,696,000 cells and even a 32-bit unsigned product wraps.

## What changed

| Upstream file | Change |
|---|---|
| Bitmap_cubical_complex.h | Start std::iota at std::size_t{0} so that its running counter has the same width as the destination index. |
| Bitmap_cubical_complex_base.h | Store strides and the running product in std::size_t. Widen each dimension before doubling it. Check the product against the backing vector's size limit and throw std::length_error on overflow. Require a 64-bit size type at build time. |
| Bitmap_cubical_complex_periodic_boundary_conditions_base.h | Apply the same checked product to factors 2N and 2N + 1 depending on each axis. |
| cubical_complex.pyx | Declare num_simplices() as size_t at the Python interface. |
| periodic_cubical_complex.pyx | Apply the same return type change for periodic and mixed boundaries. |

## Build

Tested with Python 3.11, NumPy 1.26, Cython 0.29.37, GCC 11 and Boost 1.78. Install Git, a C++17 compiler with UBSan support, Python development headers and the Boost headers. If Boost is outside the compiler's search path, set BOOST_INCLUDEDIR to the directory containing the boost folder.

~~~bash
git clone https://github.com/Wangjia7/gudhi64-cubical.git
cd gudhi64-cubical
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-build.txt
git clone --branch gudhi-release-3.10.1 --depth 1 https://github.com/GUDHI/gudhi-devel.git
bash build.sh ./gudhi-devel
python -m pip install dist/gudhi64_cubical-*.whl
~~~

The build copies the source into a temporary directory, verifies that the patch applies, runs the C++ index checks, then writes a wheel to dist. It checks the release commit for Git checkouts. You can also pass an unpacked source archive of the pinned commit. Build a fresh wheel for each Python ABI and platform.

## Example

~~~python
import numpy as np
import gudhi64

x = np.random.default_rng(42).normal(size=(32, 32, 32))
cc = gudhi64.PeriodicCubicalComplex(
    top_dimensional_cells=x,
    periodic_dimensions=[True, True, True],
)
assert cc.num_simplices() == 64**3
cc.compute_persistence()
print(cc.persistence_intervals_in_dimension(2).shape)
~~~

The example uses the usual sublevel filtration. Use the negative of a density field for a superlevel analysis and transform the endpoints consistently.

## Validation and limits

~~~bash
python -m pip install gudhi==3.10.1
python tests/regression.py
~~~

* [Index test](tests/index_test.cpp) checks 512³, 713³, 731³ and 1080³ cell products and a rejected oversize product without allocating the corresponding arrays.
* [Regression test](tests/regression.py) compares intervals in dimensions 0–3, counts and persistent Betti numbers on constant, distinct and repeated values with ordinary, periodic and mixed boundaries.
* In a prior Linux benchmark of this patch, a 512³ ordinary complex matched upstream intervals in dimensions 0–2 and sampled Betti numbers exactly. A 1080³ fully periodic complex completed persistence and interval extraction in about 7 h 47 min with a peak resident set of about 429 GiB. These figures describe a particular input and machine.

Large grids still require substantial memory. The public build has no general guarantee for a 2048³ full complex. Individual axis sizes and some Betti counts still use 32-bit types. Check interval counts before relying on 32-bit Betti-number APIs. The validation covers top-dimensional input and the paths exercised by the tests.

## Attribution

This is an independent modification of [GUDHI](https://gudhi.inria.fr/). The original bitmap cubical code is by Pawel Dlotko and the Python interfaces are by Vincent Rouvreau. Copyright 2015 and 2016 Inria. The upstream copyright and MIT permission notice are preserved in [LICENSE](LICENSE). This repository distributes the patch, build files and tests. The upstream source is obtained separately.
