"""conftest.py — pytest / testinfra configuration for molecule.

Molecule sets the MOLECULE_INVENTORY_FILE environment variable before running
pytest. testinfra picks this up automatically via the ansible backend so hosts
are resolved from the molecule inventory without any extra configuration here.

WinRM / PSRP connection details come from the molecule inventory (generated
from converge.yml vars), so no explicit backend URL is needed in the tests.
"""

from __future__ import annotations
