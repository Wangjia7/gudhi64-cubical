"""Cubical complexes with checked 64-bit indexing, based on GUDHI 3.10.1."""
from .cubical_complex import CubicalComplex
from .periodic_cubical_complex import PeriodicCubicalComplex

__version__ = "3.10.1+index64.1"
__all__ = ["CubicalComplex", "PeriodicCubicalComplex"]
