# -*- coding: utf-8 -*-
# ABOUTTHIS: Guards the key results of importable_variables_equations.ipynb.
# ABOUTTHIS: Expected values are copied from the notebook's saved outputs.
"""Test results shown in the importable_variables_equations notebook.

Each test names the notebook cell (by its execution count, ``In [n]``)
whose saved output provides the expected value. For the variable tables,
the tests check the name, default value and units of every row; symbol,
description and definition are not checked.
"""

import importlib

import pytest

from essm.variables.utils import generate_metadata_table

#: In [7]: (Name, Default value, Units) of each row.
PHYSICS_VARIABLES = [
    ('alpha_a', '-', 'm$^{2}$ s$^{-1}$'),
    ('lambda_E', '2450000.0', 'J kg$^{-1}$'),
    ('nu_a', '-', 'm$^{2}$ s$^{-1}$'),
    ('rho_a', '-', 'kg m$^{-3}$'),
    ('sigm', '5.67e-08', 'J s$^{-1}$ m$^{-2}$ K$^{-4}$'),
    ('c_pamol', '29.19', 'J K$^{-1}$ mol$^{-1}$'),
    ('c_pa', '1010.0', 'J K$^{-1}$ kg$^{-1}$'),
    ('c_pv', '1864', 'J K$^{-1}$ kg$^{-1}$'),
    ('C_wa', '-', 'mol m$^{-3}$'),
    ('D_va', '-', 'm$^{2}$ s$^{-1}$'),
    ('g', '9.81', 'm s$^{-2}$'),
    ('h_c', '-', 'J K$^{-1}$ s$^{-1}$ m$^{-2}$'),
    ('k_a', '-', 'J K$^{-1}$ m$^{-1}$ s$^{-1}$'),
    ('M_w', '0.018', 'kg mol$^{-1}$'),
    ('M_air', '0.02897', 'kg mol$^{-1}$'),
    ('M_N2', '0.028', 'kg mol$^{-1}$'),
    ('M_O2', '0.032', 'kg mol$^{-1}$'),
    ('Gr', '-', '1'),
    ('Le', '-', '1'),
    ('Nu', '-', '1'),
    ('Pr', '-', '1'),
    ('Re_c', '-', '1'),
    ('Re', '-', '1'),
    ('P_a', '-', 'Pa'),
    ('P_N2', '-', 'Pa'),
    ('P_O2', '-', 'Pa'),
    ('P_was', '-', 'Pa'),
    ('P_wa', '-', 'Pa'),
    ('R_d', '-', 'W m$^{-2}$'),
    ('R_s', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('R_u', '-', 'W m$^{-2}$'),
    ('R_mol', '8.314472', 'J K$^{-1}$ mol$^{-1}$'),
    ('T0', '273.15', 'K'),
    ('T_a', '-', 'K'),
    ('v_w', '-', 'm s$^{-1}$'),
    ('x_N2', '0.79', '1'),
    ('x_O2', '0.21', '1'),
]

#: In [9]: (Name, Default value, Units) of each row.
LEAF_ENERGY_WATER_VARIABLES = [
    ('alpha_l', '-', '1'),
    ('epsilon_l', '1.0', '1'),
    ('rho_al', '-', 'kg m$^{-3}$'),
    ('a_s', '-', '1'),
    ('a_sh', '2.0', '1'),
    ('C_wl', '-', 'mol m$^{-3}$'),
    ('E_l', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('E_lmol', '-', 'mol s$^{-1}$ m$^{-2}$'),
    ('g_bwmol', '-', 'mol s$^{-1}$ m$^{-2}$'),
    ('g_bw', '-', 'm s$^{-1}$'),
    ('g_swmol', '-', 'mol s$^{-1}$ m$^{-2}$'),
    ('g_sw', '-', 'm s$^{-1}$'),
    ('g_twmol', '-', 'mol s$^{-1}$ m$^{-2}$'),
    ('g_tw', '-', 'm s$^{-1}$'),
    ('h_c', '-', 'J K$^{-1}$ s$^{-1}$ m$^{-2}$'),
    ('H_l', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('L_A', '-', 'm$^{2}$'),
    ('L_l', '-', 'm'),
    ('Gr', '-', '1'),
    ('P_wl', '-', 'Pa'),
    ('r_bw', '-', 's m$^{-1}$'),
    ('R_la', '-', 'W m$^{-2}$'),
    ('R_ld', '-', 'W m$^{-2}$'),
    ('R_ll', '-', 'W m$^{-2}$'),
    ('R_lu', '-', 'W m$^{-2}$'),
    ('r_sw', '-', 's m$^{-1}$'),
    ('r_tw', '-', 's m$^{-1}$'),
    ('T_l', '-', 'K'),
    ('T_w', '-', 'K'),
]

#: In [11]: (Name, Default value, Units) of each row.
LEAF_RADIATION_VARIABLES = [
    ('alpha_l', '-', '1'),
    ('R_d', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('R_u', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('R_la', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('R_ld', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('R_lu', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('S_a', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('S_b', '-', 'J s$^{-1}$ m$^{-2}$'),
    ('S_s', '-', 'J s$^{-1}$ m$^{-2}$'),
]

#: In [12]: (Name, Default value, Units) of each row.
CHAMBER_INSULATION_VARIABLES = [
    ('A_i', '-', 'm$^{2}$'),
    ('c_pi', '-', 'J K$^{-1}$ kg$^{-1}$'),
    ('dT_i', '-', 'K'),
    ('L_i', '-', 'm'),
    ('lambda_i', '-', 'J K$^{-1}$ m$^{-1}$ s$^{-1}$'),
    ('Q_i', '-', 'J s$^{-1}$'),
    ('rho_i', '-', 'kg m$^{-3}$'),
]

#: In [13]: (Name, Default value, Units) of each row.
CHAMBER_MASS_VARIABLES = [
    ('F_in_mola', '-', 'mol s$^{-1}$'),
    ('F_in_molw', '-', 'mol s$^{-1}$'),
    ('F_in_v', '-', 'm$^{3}$ s$^{-1}$'),
    ('F_out_mola', '-', 'mol s$^{-1}$'),
    ('F_out_molw', '-', 'mol s$^{-1}$'),
    ('F_out_v', '-', 'm$^{3}$ s$^{-1}$'),
    ('H_c', '-', 'm'),
    ('L_A', '-', 'm$^{2}$'),
    ('L_c', '-', 'm'),
    ('n_c', '-', 'mol'),
    ('P_w_in', '-', 'Pa'),
    ('P_w_out', '-', 'Pa'),
    ('R_H_in', '-', '1'),
    ('T_d', '-', 'K'),
    ('T_in', '-', 'K'),
    ('T_out', '-', 'K'),
    ('T_room', '-', 'K'),
    ('V_c', '-', 'm$^{3}$'),
    ('W_c', '-', 'm'),
]

#: In [8]: names of the equations in essm.equations.physics.thermodynamics.
PHYSICS_EQUATIONS = [
    'eq_Le', 'eq_Cwa', 'eq_Nu_forced_all', 'eq_Dva', 'eq_alphaa', 'eq_ka',
    'eq_nua', 'eq_rhoa_Pwa_Ta', 'eq_Pa', 'eq_PN2_PO2', 'eq_PO2', 'eq_PN2',
    'eq_rhoa',
]

#: In [10]: names of the equations in essm.equations.leaf.energy_water.
LEAF_ENERGY_WATER_EQUATIONS = [
    'eq_Rs_enbal', 'eq_Rll', 'eq_Hl', 'eq_El', 'eq_Elmol', 'eq_gtw',
    'eq_gbw_hc', 'eq_Cwl', 'eq_Pwl', 'eq_Elmol_conv', 'eq_gtwmol_gtw',
    'eq_gtwmol_gtw_iso', 'eq_hc', 'eq_Re', 'eq_Gr',
]


@pytest.mark.parametrize('module_name, expected', [
    ('essm.variables.physics.thermodynamics', PHYSICS_VARIABLES),
    ('essm.variables.leaf.energy_water', LEAF_ENERGY_WATER_VARIABLES),
    ('essm.variables.leaf.radiation', LEAF_RADIATION_VARIABLES),
    ('essm.variables.chamber.insulation', CHAMBER_INSULATION_VARIABLES),
    ('essm.variables.chamber.mass', CHAMBER_MASS_VARIABLES),
], ids=['In [7]', 'In [9]', 'In [11]', 'In [12]', 'In [13]'])
def test_variable_table(module_name, expected):
    """importable_variables_equations.ipynb: generate_metadata_table rows."""
    module = importlib.import_module(module_name)
    table = generate_metadata_table(
        [getattr(module, name) for name in module.__all__])
    assert table[0] == ('Symbol', 'Name', 'Description', 'Definition',
                        'Default value', 'Units')
    assert [(row[1], row[4], row[5]) for row in table[1:]] == expected


@pytest.mark.parametrize('module_name, expected', [
    ('essm.equations.physics.thermodynamics', PHYSICS_EQUATIONS),
    ('essm.equations.leaf.energy_water', LEAF_ENERGY_WATER_EQUATIONS),
], ids=['In [8]', 'In [10]'])
def test_equation_names(module_name, expected):
    """importable_variables_equations.ipynb: equations listed per module."""
    assert list(importlib.import_module(module_name).__all__) == expected
