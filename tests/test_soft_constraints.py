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


def test_conflicting_goals_on_a_reduced_part_meet_halfway():
    """Two points tied by an equality that the solver reduces away, each
    pulled softly to a different height: no hard constraint is left in that
    part, so the weighted least-squares minimum is the answer (not a
    failure). Found when a drag's soft hold and its soft cursor pulled the
    two ends of a horizontal line apart and nothing moved."""
    solver = SketchSolver()
    a = solver.add_point(0.0, 5.0)
    b = solver.add_point(8.0, 5.0)
    solver.horizontal_points(a, b)
    hold = solver.coordinate_y(a, solver.add_param(5.0, fixed=True))
    cursor = solver.coordinate_y(b, solver.add_param(6.0, fixed=True))
    solver.set_soft(hold, 1.0)
    solver.set_soft(cursor, 1000.0)
    assert solver.solve() == SolveStatus.Success
    (_ax, ay), (_bx, by) = solver.get_point(a), solver.get_point(b)
    assert abs(ay - by) < 1e-9
    # The heavier cursor goal wins almost all the way.
    assert 5.99 < by <= 6.0


def test_a_soft_goal_can_be_weighted_again():
    """set_soft on a goal that is already soft changes its weight. Aeon
    reweights its holds between solves (least total distance); a second
    call used to find nothing, since a soft goal keeps its tag negated."""
    solver = SketchSolver()
    a = solver.add_point(0.0, 5.2)
    solver.coordinate_x(a, solver.add_param(0.0, fixed=True))
    low = solver.coordinate_y(a, solver.add_param(5.0, fixed=True))
    high = solver.coordinate_y(a, solver.add_param(6.0, fixed=True))
    solver.set_soft(low, 1.0)
    solver.set_soft(high, 1.0)
    assert solver.solve() == SolveStatus.Success
    assert abs(solver.get_point(a)[1] - 5.5) < 1e-6
    # The scale multiplies the error, so the cost goes as its square: 3 to 1
    # in scale is 9 to 1 in weight.
    solver.set_soft(low, 3.0)
    assert solver.solve() == SolveStatus.Success
    assert abs(solver.get_point(a)[1] - 5.1) < 1e-6
