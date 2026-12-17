# -*- coding: utf-8 -*-
# ABOUTTHIS: Guards the key results of docs/examples/api_features.ipynb.
# ABOUTTHIS: Expected values are copied from the notebook's saved outputs.
"""Test results shown in the api_features notebook.

Each test names the notebook cell (by its execution count, ``In [n]``)
whose saved output provides the expected value.
"""

from types import SimpleNamespace

import pytest

from essm.equations import Equation
from essm.variables import Variable
from essm.variables.units import SI_EXTENDED_DIMENSIONS
from essm.variables.utils import (generate_metadata_table, get_allparents,
                                  get_parents)
from sympy import Derivative, Eq, Integral, exp, solve
from sympy.physics.units import (convert_to, hour, inch, kelvin, meter, mole,
                                 pascal, second)


@pytest.fixture(scope='module')
def nb():
    """Define the Variables and Equations of the notebook.

    Shipped variables are imported here and not at module level: collecting
    this module must not change the global registry that other test modules
    see.
    """
    from essm.variables.physics.thermodynamics import (M_w, P_wa, R_mol,
                                                       lambda_E)

    class P_g(Variable):
        """Pressure of gas."""

        unit = pascal


    class V_g(Variable):
        """Volume of gas."""

        unit = meter**3


    class n_g(Variable):
        """Amount of gas."""

        unit = mole


    class n_w(Variable):
        """Amount of water."""

        unit = mole


    class T_g(Variable):
        """Temperature of gas."""

        unit = kelvin


    class Delta_Pwa(Variable):
        """Slope of saturated vapour pressure, $\\partial P_{wa} / \\partial T_g$"""  # noqa: E501

        expr = Derivative(P_wa, T_g)
        latex_name = r'\Delta'


    class x(Variable):
        """Positive real variable."""

        assumptions = {'positive': True, 'real': True}


    class eq_ideal_gas_law(Equation):
        """Ideal gas law."""

        expr = Eq(P_g * V_g, n_g * R_mol * T_g)


    class eq_Pg(eq_ideal_gas_law.definition):
        """Calculate pressure of ideal gas."""

        expr = Eq(P_g, solve(eq_ideal_gas_law, P_g, dict=True)[0][P_g])


    class eq_Pwa_nw(eq_Pg.definition):
        """Calculate vapour pressure from amount of water in gas."""

        expr = Eq(P_wa, eq_Pg.rhs.subs(n_g, n_w))


    class eq_Pwa_CC(Equation):
        """Clausius-Clapeyron P_wa as function of T_g."""

        class p_CC1(Variable):
            """Internal parameter of eq_Pwl."""

            unit = pascal
            latex_name = '611'
            default = 611.

        class p_CC2(Variable):
            """Internal parameter of eq_Pwl."""

            unit = kelvin
            latex_name = '273'
            default = 273.

        expr = Eq(P_wa, p_CC1 * exp(
            -M_w * lambda_E * (1 / T_g - 1 / p_CC2) / R_mol))

    return SimpleNamespace(**locals())


def cc_defaults(nb):
    """Return the notebook's default values (its ``Variable.__defaults__``)."""
    return {
        nb.M_w: 0.018,
        nb.lambda_E: 2.45e6,
        nb.R_mol: 8.314472,
        nb.eq_Pwa_CC.definition.p_CC1: 611.,
        nb.eq_Pwa_CC.definition.p_CC2: 273.,
    }


def assert_clausius_clapeyron(nb, notebook_approx, expr, temperature):
    """Assert ``expr`` is P_wa = 167405731976.232*exp(-5304.00487246815/T)."""
    assert expr.lhs == nb.P_wa
    coefficient, exponential = expr.rhs.as_coeff_Mul()
    assert float(coefficient) == notebook_approx(167405731976.232)
    assert exponential.func == exp
    exponent = float(exponential.args[0] * temperature)
    assert exponent == notebook_approx(-5304.00487246815)


def test_derived_unit_of_expression_variable(nb):
    """api_features.ipynb In [15]: Delta_Pwa.definition.unit is Pa/K."""
    assert nb.Delta_Pwa.definition.unit == pascal / kelvin


def test_metadata_table_of_expression_variable(nb):
    """api_features.ipynb In [17]: generate_metadata_table([Delta_Pwa])."""
    assert generate_metadata_table([nb.Delta_Pwa]) == [
        ('Symbol', 'Name', 'Description', 'Definition', 'Default value',
         'Units'),
        ('$\\Delta$', 'Delta_Pwa',
         'Slope of saturated vapour pressure, '
         '$\\partial P_{wa} / \\partial T_g$',
         '$\\frac{d}{d T_g} P_{wa}$', '-', 'Pa K$^{-1}$'),
    ]


def test_assumptions_restrict_solutions(nb):
    """api_features.ipynb In [18]: solve(x**2 - 1) gives [1]."""
    assert solve(nb.x**2 - 1) == [1]


def test_inconsistent_units_raise(nb):
    """api_features.ipynb In [21]: dropping T_g breaks the ideal gas law."""
    P_g, V_g, n_g, R_mol = nb.P_g, nb.V_g, nb.n_g, nb.R_mol
    with pytest.raises(ValueError, match='Dimension of "R_mol\\*n_g"'):
        class eq_ideal_gas_law_wrong(Equation):
            """Ideal gas law without temperature."""

            expr = Eq(P_g * V_g, n_g * R_mol)


def test_solve_ideal_gas_law(nb):
    """api_features.ipynb In [23]: solve for P_g gives R_mol*T_g*n_g/V_g."""
    assert solve(nb.eq_ideal_gas_law, nb.P_g, dict=True) == [
        {nb.P_g: nb.R_mol * nb.T_g * nb.n_g / nb.V_g}]


def test_parents_of_derived_equation(nb):
    """api_features.ipynb In [25], In [29], In [30]: eq_Pwa_nw and parents."""
    assert nb.eq_Pwa_nw.rhs == nb.R_mol * nb.T_g * nb.n_w / nb.V_g
    assert get_parents(nb.eq_Pwa_nw) == {'eq_Pg'}
    assert get_allparents(nb.eq_Pwa_nw) == {'eq_Pg', 'eq_ideal_gas_law'}


def test_pressure_of_ideal_gas(nb, notebook_approx):
    """api_features.ipynb In [32]: eq_Pg.subs(...) gives P_g = 249.42."""
    result = nb.eq_Pg.subs(
        {nb.R_mol: 8.314, nb.T_g: 300, nb.n_g: 0.1, nb.V_g: 1})
    assert result.lhs == nb.P_g
    assert float(result.rhs) == notebook_approx(249.42)


def test_dimensionless_exponent_required(nb):
    """api_features.ipynb In [35]: 1/T_g in exp() is rejected."""
    P_wa, M_w, lambda_E, R_mol, T_g = (
        nb.P_wa, nb.M_w, nb.lambda_E, nb.R_mol, nb.T_g)
    with pytest.raises(ValueError, match='Dimension of "1/T_g"'):
        class eq_Pwa_CC_wrong(Equation):
            """Clausius-Clapeyron with bare numbers."""

            expr = Eq(P_wa, 611. * exp(
                -M_w * lambda_E * (1 / T_g - 1 / 273.) / R_mol))


def test_clausius_clapeyron_at_defaults(nb, notebook_approx):
    """api_features.ipynb In [38]: eq_Pwa_CC.subs(Variable.__defaults__)."""
    assert_clausius_clapeyron(
        nb, notebook_approx, nb.eq_Pwa_CC.subs(cc_defaults(nb)), nb.T_g)


def test_clausius_clapeyron_from_integral_of_slope(nb, notebook_approx):
    """api_features.ipynb In [45]: integrating Delta_Pwa gives In [38]."""
    P_wa, Delta_Pwa, T_g = nb.P_wa, nb.Delta_Pwa, nb.T_g

    class T_a1(Variable):
        """Air temperature"""

        unit = kelvin

    class T_a2(Variable):
        """Air temperature"""

        unit = kelvin

    class P_wa1(Variable):
        """P_wa at T1"""

        unit = pascal

    class eq_Pwa_Delta(Equation):
        """P_wa deduced from the integral of Delta"""

        expr = Eq(P_wa, P_wa1 + Integral(Delta_Pwa, (T_g, T_a1, T_a2)))

    expr_Delta = nb.eq_Pwa_CC.rhs.diff(T_g)
    expr = Eq(P_wa, eq_Pwa_Delta.rhs.replace(Delta_Pwa, expr_Delta).doit())
    vdict = cc_defaults(nb)
    vdict[T_a1] = 273.
    vdict[P_wa1] = nb.eq_Pwa_CC.rhs.subs(T_g, T_a1).subs(vdict)
    assert_clausius_clapeyron(nb, notebook_approx, expr.subs(vdict), T_a2)


def test_unit_conversion_to_si(notebook_approx):
    """api_features.ipynb In [46]: 0.3 inch/hour is 2.11666666666667e-6 m/s."""
    unit1 = inch / hour
    unit2 = Variable.get_dimensional_expr(unit1).subs(SI_EXTENDED_DIMENSIONS)
    result = convert_to(0.3 * unit1, unit2)
    assert float(result / (meter / second)) == notebook_approx(2.11666666666667e-6)
