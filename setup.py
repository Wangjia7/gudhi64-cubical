"""Build the two extensions from a patched copy of GUDHI."""
import os
from pathlib import Path

import numpy
from Cython.Build import cythonize
from setuptools import Extension, setup

src = Path(os.environ['GUDHI_SOURCE']).resolve() / 'src'
includes = [
    numpy.get_include(), src / 'python/include', src / 'python/gudhi',
    *sorted(src.glob('*/include')),
]
if os.environ.get('BOOST_INCLUDEDIR'):
    includes.append(Path(os.environ['BOOST_INCLUDEDIR']).resolve())

exts = [
    Extension(
        'gudhi64.' + name,
        [str(src / 'python/gudhi' / (name + '.pyx'))],
        include_dirs=[str(p) for p in includes],
        language='c++',
        extra_compile_args=['-O3', '-std=c++17'],
    )
    for name in ('cubical_complex', 'periodic_cubical_complex')
]
setup(
    name='gudhi64-cubical',
    version='3.10.1+index64.1',
    description='Isolated GUDHI 3.10.1 cubical extensions with wider cell indexing',
    packages=['gudhi64'],
    install_requires=['numpy>=1.23,<2'],
    ext_modules=cythonize(exts, compiler_directives={'language_level': 3}),
)
