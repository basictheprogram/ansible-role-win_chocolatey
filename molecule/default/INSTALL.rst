Molecule Test Environment — Installation
=========================================

Requirements
------------

* Python >= 3.11
* A **Windows** Docker host (Windows containers cannot run on Linux Docker).
  Set the ``WINDOWS_DOCKER_HOST`` environment variable to its IP or hostname.

Install Python dependencies
---------------------------

Use a virtual environment::

    python3 -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate

    pip install \
        molecule \
        "molecule-plugins[docker]" \
        ansible-core>=2.20 \
        pytest-testinfra \
        pypsrp

Install Galaxy role dependencies
---------------------------------

::

    ansible-galaxy role install -r molecule/default/requirements.yml

Running the tests
-----------------

Full sequence (create → prepare → converge → idempotence → verify → destroy)::

    export WINDOWS_DOCKER_HOST=<your-windows-docker-host>
    molecule test

Individual steps::

    molecule create
    molecule prepare       # installs OpenSSH on the Windows instance
    molecule converge      # applies realtime.win_chocolatey
    molecule idempotence   # re-runs converge, asserts zero changes
    molecule verify        # runs pytest / testinfra tests
    molecule destroy

Run only the testinfra tests against an already-converged instance::

    molecule verify

Run pytest directly (requires MOLECULE_INVENTORY_FILE to be set by molecule)::

    molecule verify -- -v --tb=long
