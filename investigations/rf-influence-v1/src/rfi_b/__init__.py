"""rfi_b: labeller B, an implementation of the linear-stability label that is independent of
src/rfi (labeller A).  Written from PROTOCOL.md section 2 and the mathematics only.

Modules
  jacobi     Jacobi coordinates of the planar three-body problem (centre of mass removed exactly)
  dp853      double precision: SciPy DOP853, hand-written equations of motion + variational equations
  taylor_fp  multiprecision: fixed-point Taylor-series integrator (integer arithmetic), written here
  reduce     explicit symplectic reduction 8 x 8 -> 4 x 4 (energy / time shift, angular momentum /
             rotation), stability indices, signed margin, invariant checks
  labeller   precision ladder, error estimate, verdict

Nothing here imports rfi.stability, rfi.labels, rfi.hill or rfi.dynamics.
"""
__version__ = "0.1"
