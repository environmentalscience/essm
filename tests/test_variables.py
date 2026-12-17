# -*- coding: utf-8 -*-
"""Test variables."""

import pytest

from essm.variables import Variable
from essm._generator import VariableWriter
from essm.variables.units import (derive_baseunit, derive_unit, joule,
                                  kilogram, markdown, meter, second)
from essm.variables.utils import generate_metadata_table
from sympy import Eq, exp


class demo_variable(Variable):
    """Test variable."""

    default = 1
    unit = meter


class demo_variable1(Variable):
    """Test variable."""

    default = 1
    unit = meter


class demo_expression_variable(Variable):
    """Test expression variable."""

    expr = 2 * demo_variable


class lambda_E(Variable):
    unit = joule / kilogram


class E_lmass(Variable):
    unit = kilogram / (meter ** 2 * second)


class E_l(Variable):
    unit = joule / (meter ** 2 * second)


def test_variable_definition():
    """Test variable definition."""
    assert demo_variable.definition.default == 1
    assert demo_expression_variable.subs(Variable.__expressions__) \
        == 2 * demo_variable
    assert demo_expression_variable.definition.unit == meter


def test_local_definition():
    """Test local variable definition."""

    class local_definition(Variable):
        """Local definition."""
        unit = joule

        class local_variable(Variable):
            """Local variable."""
            unit = kilogram * meter ** 2 / second ** 2
            default = 2

        expr = 1.5 * local_variable

    assert local_definition.__doc__ == local_definition.definition.__doc__
    # 1.5 makes the result a Float, and SymPy >= 1.13 no longer treats
    # Float(3.0) == 3 as equal, so compare with a float.
    assert local_definition.definition.expr.subs(Variable.__defaults__) == 3.0
    assert local_definition.definition.unit == joule


def test_none_default_is_no_default():
    """Test that ``default = None`` stores no default.

    VariableWriter writes ``default = None`` for Variables without one.
    """

    class demo_none_default(Variable):
        """Variable without a default value."""
        unit = meter
        default = None

    assert demo_none_default not in Variable.__defaults__


def test_integer_division_in_expr_is_exact():
    """The class-body transformer turns ``1/3`` in ``expr`` into a Rational."""

    class demo_third(Variable):
        """Variable defined as a third of demo_variable."""
        unit = meter
        expr = 1/3 * demo_variable

    assert demo_third.definition.expr == demo_variable / 3


def test_unit_check():
    """Test unit validation."""

    class valid_unit(Variable):
        expr = 3 * demo_variable
        unit = meter

    with pytest.raises(ValueError):

        class invalid_unit(Variable):
            expr = 4 * demo_variable
            unit = second


def test_symbolic():
    """Test that variables behave like symbols"""

    class l1(Variable):
        """Length"""
        unit = meter

    class l2(Variable):
        """Length"""
        unit = meter

    assert Eq(l1, -l2) is not False


def test_assumption():
    """Test that assumptions passed to Variable are stored"""
    class x(Variable):
        """Positive real variable."""

        assumptions = {'positive': True, 'real': True}

    assert x.is_positive is True


def test_derive_unit():
    """Test derive_unit from expression."""

    assert derive_baseunit(2 * lambda_E * E_lmass) \
        == kilogram / second ** 3
    assert derive_unit(2 * lambda_E * E_lmass) \
        == joule / (meter ** 2 * second)
    assert derive_unit(E_l / E_l) == 1
    assert(derive_unit(demo_variable - demo_variable1)) \
        == meter
    with pytest.raises(ValueError):
        derive_unit(lambda_E + E_lmass)

    class dimensionless(Variable):
        expr = demo_variable / demo_expression_variable

    assert dimensionless.definition.unit == 1

    class var_joule(Variable):
        unit = joule

    class var_joule_base(Variable):
        unit = kilogram * meter ** 2 / second ** 2

    assert derive_baseunit(exp(var_joule / var_joule_base)) == 1


def test_remove_variable_from_registry():
    """Check is the variable is removed from registry."""

    class removable(Variable):
        """Should be removed."""

    with pytest.warns(UserWarning):
        del Variable[removable]

    assert removable not in Variable.__registry__

    with pytest.raises(KeyError):
        del Variable[removable]


def test_latex():
    """Test latex representaiton of variables."""

    from sympy import latex

    class lmbda(Variable):
        """Test variable."""
        latex_name = 'L'

    assert latex(lmbda) == 'L'


def test_markdown():
    """Check markdown representation of units."""
    assert markdown(kilogram * meter / second ** 2) == 'kg m s$^{-2}$'
    assert markdown(meter / second) == 'm s$^{-1}$'
    assert markdown(second / meter) == 's m$^{-1}$'


def test_generate_metadata_table():
    """Check display of table of units."""
    assert generate_metadata_table([demo_expression_variable, E_l, lambda_E]) \
        == [('Symbol', 'Name', 'Description', 'Definition', 'Default value',
             'Units'),
            ('$\\lambda_E$', 'lambda_E', 'Latent heat of evaporation.', '',
            '2450000.0', 'J kg$^{-1}$'),
            ('$demo_expression_variable$', 'demo_expression_variable',
            'Test expression variable.', '$2 demo_variable$', '-', 'm'),
            ('$E_l$', 'E_l',
            'Latent heat flux from leaf.', '', '-', 'J s$^{-1}$ m$^{-2}$')]


def test_variable_writer(tmpdir):
    """VariableWriter creates importable file with variable definitions."""
    from essm.variables.physics.thermodynamics import c_pa
    g = {}
    writer_td = VariableWriter(docstring='Test of Variable_writer.')
    writer_td.newvar(
        'g',
        units=meter / second ** 2,
        default=9.81
    )
    writer_td.var(c_pa)
    writer_td.var(demo_variable)
    writer_td.var(demo_expression_variable)
    eq_file = tmpdir.mkdir('test').join('test_variables.py')
    writer_td.write(eq_file.strpath)
    with open(eq_file, "rb") as source_file:
        code = compile(eq_file.read(), eq_file, "exec")
    exec(code, g)
    assert g['g'].definition.default == 9.81
    assert g['c_pa'].definition.unit == c_pa.definition.unit
    assert g['demo_expression_variable'].definition.expr \
        == demo_expression_variable.definition.expr



def _write_and_import(writer, tmpdir, filename):
    """Write ``writer`` to ``filename`` and return the module's namespace.

    SyntaxWarnings raised while compiling the module are errors.
    """
    import warnings

    var_file = tmpdir.mkdir('test').join(filename)
    writer.write(var_file.strpath)
    g = {}
    with warnings.catch_warnings():
        warnings.simplefilter('error', SyntaxWarning)
        code = compile(var_file.read(), var_file.strpath, "exec")
    exec(code, g)
    return g


def test_variable_writer_imports_derivative_and_integral(tmpdir):
    """Written Variables import Derivative and Integral used in an ``expr``.

    api_features.ipynb In [49] re-imports a written Variable defined as
    ``Derivative(P_wa, T_g)``.
    """
    from sympy import Derivative, Integral

    class demo_slope(Variable):
        """Slope of demo_variable over demo_variable1."""

        expr = Derivative(demo_variable, demo_variable1)

    class demo_area(Variable):
        """Integral of demo_variable over demo_variable1."""

        expr = Integral(demo_variable, demo_variable1)

    writer_td = VariableWriter(docstring='Test of Variable_writer.')
    writer_td.var(demo_variable)
    writer_td.var(demo_variable1)
    writer_td.var(demo_slope)
    writer_td.var(demo_area)
    g = _write_and_import(writer_td, tmpdir, 'test_derivative.py')
    assert g['demo_slope'].definition.expr \
        == Derivative(g['demo_variable'], g['demo_variable1'])
    assert g['demo_area'].definition.expr \
        == Integral(g['demo_variable'], g['demo_variable1'])


def test_variable_writer_keeps_backslashes_in_docstring(tmpdir):
    r"""Written Variables keep LaTeX backslashes in their docstrings.

    api_features.ipynb In [49] writes ``Delta_Pwa``, whose docstring holds
    ``$\partial P_{wa} / \partial T_g$``. An invalid escape sequence such as
    ``\p`` is a SyntaxWarning on Python 3.12+.
    """

    class demo_latex_doc(Variable):
        r"""Slope, $\partial demo / \partial t$."""

        unit = meter

    writer_td = VariableWriter(docstring='Test of Variable_writer.')
    writer_td.var(demo_latex_doc)
    g = _write_and_import(writer_td, tmpdir, 'test_latex_doc.py')
    assert g['demo_latex_doc'].__doc__ == demo_latex_doc.__doc__
