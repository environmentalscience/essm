# -*- coding: utf-8 -*-
# ABOUTTHIS: Shared pytest fixtures for the essm test suite.
# ABOUTTHIS: Holds the notebook float comparison and the writer import helper.
"""Shared test fixtures."""

import warnings

import pytest


@pytest.fixture
def notebook_approx():
    """Compare floats to the 15 significant digits the notebooks show."""
    def compare(expected):
        return pytest.approx(expected, rel=1e-13, abs=0)
    return compare


@pytest.fixture
def write_and_import(tmpdir):
    """Return a function that writes a writer's module and imports it.

    The function writes ``writer`` to ``filename`` in a temporary directory
    and returns the module's namespace. SyntaxWarnings raised while
    compiling the module are errors.
    """
    def write_and_import(writer, filename):
        module_file = tmpdir.join(filename)
        writer.write(module_file.strpath)
        g = {}
        with warnings.catch_warnings():
            warnings.simplefilter('error', SyntaxWarning)
            code = compile(module_file.read(), module_file.strpath, "exec")
        exec(code, g)
        return g
    return write_and_import
