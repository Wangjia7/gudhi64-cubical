"""Compare both installed modules on identical inputs. No external datasets."""
import numpy as np
import gudhi
import gudhi64

if gudhi.__version__ != '3.10.1':
    raise RuntimeError('Install the unmodified gudhi==3.10.1 for this test')


def intervals(complex_, dim):
    a = complex_.persistence_intervals_in_dimension(dim)
    return a[np.lexsort((a[:, 1], a[:, 0]))]


def check(field, axes):
    args = dict(top_dimensional_cells=field)
    name = 'CubicalComplex'
    if axes is not None:
        args['periodic_dimensions'] = axes
        name = 'PeriodicCubicalComplex'
    original, patched = [getattr(api, name)(**args) for api in (gudhi, gudhi64)]
    expected = 1
    for n, periodic in zip(field.shape, axes or [False] * 3):
        expected *= 2 * n + int(not periodic)
    for obj in (original, patched):
        np.testing.assert_equal(obj.num_simplices(), expected)
        obj.compute_persistence()
    for dim in range(4):
        np.testing.assert_array_equal(intervals(original, dim), intervals(patched, dim))
    for level in [-1, 0, 1, 3, 6, 120]:
        np.testing.assert_array_equal(original.persistent_betti_numbers(level, level),
                                      patched.persistent_betti_numbers(level, level))


rng = np.random.default_rng(381)
shape = (4, 5, 6)
for x in (np.ones(shape), rng.permutation(120).reshape(shape).astype(float),
          rng.integers(0, 5, shape).astype(float)):
    for mask in (None, [True] * 3, [True, False, True]):
        check(x, mask)
print('PASS: 9 cubical comparisons, dimensions 0 through 3')
