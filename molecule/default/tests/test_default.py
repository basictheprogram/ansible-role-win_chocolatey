"""test_default.py — testinfra tests for the realtime.win_chocolatey role.

These tests verify the observable state of the Windows host after the role
has been applied by molecule converge.  Each test asserts exactly one thing
so failures are unambiguous.

Run via molecule:
    molecule verify

Run directly (requires MOLECULE_INVENTORY_FILE to be set):
    pytest molecule/default/tests/ -v

Dependencies (pip):
    pytest-testinfra
    pypsrp          # WinRM / PSRP transport
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from testinfra.host import Host


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _choco_feature_list(host: Host) -> str:
    """Return the stdout of 'choco feature list --local-only'.

    Asserts the command succeeded so callers only handle the string output.
    """
    result = host.run("choco feature list --local-only")
    assert result.rc == 0, f"'choco feature list' failed (rc={result.rc}):\n{result.stderr}"
    return result.stdout


# ---------------------------------------------------------------------------
# Chocolatey binary
# ---------------------------------------------------------------------------


class TestChocolateyInstalled:
    """Chocolatey must be present and executable after role application."""

    def test_choco_on_path(self, host: Host) -> None:
        """choco.exe must be discoverable via 'where'."""
        result = host.run("where choco")
        assert result.rc == 0, f"choco.exe not found on PATH.\nstderr: {result.stderr}"

    def test_choco_version_command_succeeds(self, host: Host) -> None:
        """'choco --version' must exit 0."""
        result = host.run("choco --version")
        assert result.rc == 0, f"'choco --version' failed (rc={result.rc}):\n{result.stderr}"

    def test_choco_version_is_v2_or_higher(self, host: Host) -> None:
        """Chocolatey v2+ is required for the ignore_pinned parameter."""
        result = host.run("choco --version")
        assert result.rc == 0
        version_string = result.stdout.strip()
        major = int(version_string.split(".")[0])
        assert major >= 2, f"Expected Chocolatey >= 2.x for ignore_pinned support, got {version_string}"


# ---------------------------------------------------------------------------
# Chocolatey feature flags (set explicitly by the role)
# ---------------------------------------------------------------------------


class TestChocolateyFeatures:
    """Feature flags must match the values the role enforces."""

    def test_allow_global_confirmation_enabled(self, host: Host) -> None:
        """AllowGlobalConfirmation must be Enabled."""
        output = _choco_feature_list(host)
        assert "allowGlobalConfirmation - Enabled" in output, (
            f"Expected allowGlobalConfirmation to be Enabled.\nFeature list output:\n{output}"
        )

    def test_repo_optimizations_disabled(self, host: Host) -> None:
        """UsePackageRepositoryOptimizations must be Disabled."""
        output = _choco_feature_list(host)
        assert "usePackageRepositoryOptimizations - Disabled" in output, (
            f"Expected usePackageRepositoryOptimizations to be Disabled.\nFeature list output:\n{output}"
        )


# ---------------------------------------------------------------------------
# Chocolatey directory layout
# ---------------------------------------------------------------------------


class TestChocolateyDirectories:
    """Key Chocolatey directories must exist after installation."""

    def test_chocolatey_root_exists(self, host: Host) -> None:
        r"""C:\\ProgramData\\chocolatey must exist and be a directory."""
        path = host.file("C:\\ProgramData\\chocolatey")
        assert path.exists, "C:\\ProgramData\\chocolatey does not exist"
        assert path.is_directory, "C:\\ProgramData\\chocolatey exists but is not a directory"

    def test_chocolatey_bin_exists(self, host: Host) -> None:
        r"""C:\\ProgramData\\chocolatey\\bin must exist (contains choco.exe)."""
        path = host.file("C:\\ProgramData\\chocolatey\\bin")
        assert path.exists, "C:\\ProgramData\\chocolatey\\bin does not exist"
        assert path.is_directory
