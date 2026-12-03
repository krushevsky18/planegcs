"""Soft constraints (FreeCAD's drag mode): ``set_soft`` turns a tag into a
weighted goal that solve() meets as nearly as the hard constraints allow."""

from planegcs import SketchSolver, SolveStatus


def _fixed_point(solver: SketchSolver, x: float, y: float) -> int:
    return solver.add_point_from_params(
        solver.add_param(x, fixed=True), solver.add_param(y, fixed=True)
    )


def test_soft_goal_yields_to_hard_constraint():
    """A point held on y = 0 and pulled softly toward (3, 5) lands at (3, 0)."""
    solver = SketchSolver()
    anchor = _fixed_point(solver, 0.0, 0.0)
    target = _fixed_point(solver, 3.0, 5.0)
    p = solver.add_point(1.0, 1.0)
    solver.horizontal_points(anchor, p)
    goal = solver.coincident(p, target)
    solver.set_soft(goal)
    assert solver.solve() == SolveStatus.Success
    x, y = solver.get_point(p)
    assert abs(x - 3.0) < 1e-6
    assert abs(y) < 1e-9
