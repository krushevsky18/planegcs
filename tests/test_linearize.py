"""``linearize``: the constraints' errors and gradients, for a caller's own optimizer."""

import numpy as np

from planegcs import SketchSolver


def test_linearize_matches_finite_differences():
    solver = SketchSolver()
    a = solver.add_point(0.0, 0.0)
    b = solver.add_point(3.0, 4.0)
    length = solver.add_param(6.0, fixed=True)
    tag = solver.p2p_distance(a, b, length)
    params, tags, errors, jac, values = solver.linearize()
    assert list(tags) == [tag]
    assert list(values) == [0.0, 0.0, 3.0, 4.0]
    solver.set_params([int(p) for p in params], [0.0, 0.0, 3.0, 4.0])
    assert jac.shape == (1, 4) and len(params) == 4
    assert abs(errors[0] - solver.constraint_error(tag)) < 1e-12
    step = 1e-6
    for column, param in enumerate(params):
        start = solver.get_param(int(param))
        solver.set_param(int(param), start + step)
        ahead = solver.constraint_error(tag)
        solver.set_param(int(param), start - step)
        behind = solver.constraint_error(tag)
        solver.set_param(int(param), start)
        assert abs(jac[0, column] - (ahead - behind) / (2 * step)) < 1e-6
    assert np.count_nonzero(jac) == 4


def test_linearize_leaves_fixed_params_out():
    solver = SketchSolver()
    x = solver.add_param(1.0, fixed=True)
    y = solver.add_param(2.0, fixed=True)
    anchor = solver.add_point_from_params(x, y)
    p = solver.add_point(5.0, 5.0)
    solver.horizontal_points(anchor, p)
    params, _tags, errors, jac, _values = solver.linearize()
    assert len(params) == 2 and jac.shape == (1, 2)
    assert abs(abs(errors[0]) - 3.0) < 1e-12
