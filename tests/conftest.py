# -*- coding: utf-8 -*-
# ABOUTTHIS: Shared pytest fixtures for the essm test suite.
# ABOUTTHIS: Holds the float comparison used by the notebook result tests.
"""Shared test fixtures."""

import pytest


@pytest.fixture
def approx():
    """Compare floats to the 15 significant digits the notebooks show."""
    def compare(expected):
        return pytest.approx(expected, rel=1e-13, abs=0)
    return compare
