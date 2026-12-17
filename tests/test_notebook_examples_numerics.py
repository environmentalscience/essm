# -*- coding: utf-8 -*-
# ABOUTTHIS: Guards the key results of docs/examples/examples_numerics.ipynb.
# ABOUTTHIS: Expected values are copied from the notebook's saved outputs.
"""Test results shown in the examples_numerics notebook.

Each test names the notebook cell (by its execution count, ``In [n]``)
whose saved output provides the expected value. The notebook uses the
Equations written by api_features.ipynb; the tests use the same Equations
as shipped in :mod:`essm.equations.physics.thermodynamics`.

Not covered, because they do not run on the locked stack: the Theano
cells (Theano is not a dependency) and the autowrap cells (they need a
Fortran or C compiler).
"""

import pytest

from essm.variables import Variable
from essm.variables.utils import subs_eq
from sympy import nsolve



def approx(expected):
    """Compare floats to the 15 significant digits the notebook shows."""
    return pytest.approx(expected, rel=1e-13, abs=0)


def test_lewis_number_at_300_kelvin():
    """examples_numerics.ipynb In [7]: subs_eq(eq_Le, ...) gives 0.888..."""
    from essm.equations.physics.thermodynamics import eq_Dva, eq_Le, eq_alphaa
    from essm.variables.physics.thermodynamics import Le, T_a
    vdict = Variable.__defaults__.copy()
    vdict[T_a] = 300.
    result = subs_eq(eq_Le, [eq_alphaa, eq_Dva], vdict)
    assert result.lhs == Le
    assert float(result.rhs) == approx(0.888446215139442)


def test_reynolds_number_from_nusselt_number():
    """examples_numerics.ipynb In [14]: nsolve gives Re = 690263.034644600."""
    from essm.equations.physics.thermodynamics import eq_Nu_forced_all
    from essm.variables.physics.thermodynamics import Nu, Pr, Re_c
    vdict = Variable.__defaults__.copy()
    vdict[Pr] = 0.71
    vdict[Re_c] = 3000.
    vdict[Nu] = 1000.
    result = nsolve(eq_Nu_forced_all.subs(vdict), 1000.)
    assert float(result) == approx(690263.034644600)
