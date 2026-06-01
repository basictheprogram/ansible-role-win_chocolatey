# realtime.win_chocolatey

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Installs and configures [Chocolatey](https://chocolatey.org) on Windows hosts.
Manages package installation, removal, upgrades, and version pinning. Supports
Chocolatey feature flags, private repository sources, and service
stop/start around package operations. Package lists are aggregated from host
and group vars, allowing inventory-driven package management across multiple
groups without variable merging boilerplate.

---

## Requirements

| Requirement | Version |
|---|---|
| ansible-core | >= 2.20 |
| [chocolatey.chocolatey](https://galaxy.ansible.com/ui/repo/published/chocolatey/chocolatey/) collection | >= 1.6.0 |
| [ansible.windows](https://galaxy.ansible.com/ui/repo/published/ansible/windows/) collection | >= 2.0.0 |
| Target OS | Windows (PowerShell >= 5.0) |

Install collections:

```bash
ansible-galaxy collection install chocolatey.chocolatey ansible.windows
```

---

## Role Variables

### Package lists (`defaults/main.yml`)

The four seed variables below are defined in `defaults/main.yml` and start
as empty lists. At runtime the role scans `hostvars` for keys ending with
the matching suffix and unions them into each list — so each inventory group
contributes its own entries without overwriting another group's list.

| Variable suffix | Type | Default | Description |
|---|---|---|---|
| `*_chocolatey_packages` | list of strings | `[]` | Packages to install via `choco install`. |
| `*_chocolatey_msu` | list of strings | `[]` | MSU/Windows Update packages. Installed under SYSTEM elevation. |
| `*_chocolatey_packages_pinned` | list of dicts | `[]` | Packages to install at a fixed version and pin. Each entry requires `name` (string) and `version` (string). |
| `*_chocolatey_remove_packages` | list of strings | `[]` | Packages to uninstall. Cache entries are also removed. |

Example group var file (`group_vars/workstations.yml`):

```yaml
workstations_chocolatey_packages:
  - git
  - vscode
  - notepadplusplus

workstations_chocolatey_packages_pinned:
  - name: googlechrome
    version: "124.0.6367.60"
```

### Private repositories

| Variable | Type | Default | Description |
|---|---|---|---|
| `chocolatey_private_repositories` | list of dicts | undefined | Private Chocolatey sources to register. Each entry requires `name` (string), `url` (string), `enabled` (bool), and optionally `priority` (int, default `0`). |

Example:

```yaml
chocolatey_private_repositories:
  - name: my-nexus
    url: https://nexus.example.com/repository/chocolatey-proxy/
    enabled: true
    priority: 1
```

### Services

| Variable | Type | Default | Description |
|---|---|---|---|
| `chocolatey_services` | list of strings | undefined | Windows service names to stop before package operations and restart afterward. Useful when packages replace running services. |

Example:

```yaml
chocolatey_services:
  - MySoftwareService
```

### Checksum-ignored packages (`defaults/main.yml`)

| Variable suffix | Type | Default | Description |
|---|---|---|---|
| `*_chocolatey_packages_ignore_checksums` | list of strings | `[]` | Packages that require `--ignore-checksums` during install and upgrade. Discovered from hostvars the same way as other package lists. Automatically excluded from `choco upgrade all` and upgraded individually. |

Example:

```yaml
workstations_chocolatey_packages_ignore_checksums:
  - cura-new
```

### Upgrade behaviour

| Variable | Type | Default | Description |
|---|---|---|---|
| `win_upgrade_pinned_packages` | bool | `false` | When `true`, pinned packages are included in the `choco upgrade all` run. Pass via `--extra-vars`. Requires `chocolatey.chocolatey >= 1.6.0` (`ignore_pinned` parameter). |
| `chocolatey_upgrade_except` | list of strings | `[]` | Packages to skip during `choco upgrade all`, for reasons unrelated to checksum handling. Packages in `chocolatey_packages_ignore_checksums` are excluded automatically without listing them here. |

Example — exclude a package from `upgrade all` entirely:

```yaml
chocolatey_upgrade_except:
  - some-manually-managed-package
```

---

## Task Flow

The role executes in this order:

1. **Variable aggregation** — scans `hostvars` for keys matching the
   five suffixes (`*_chocolatey_packages`, `*_chocolatey_msu`,
   `*_chocolatey_packages_pinned`, `*_chocolatey_remove_packages`,
   `*_chocolatey_packages_ignore_checksums`) and unions each into
   the corresponding base list.
2. **Chocolatey bootstrap** — ensures Chocolatey is installed and
   configures feature flags (`allowGlobalConfirmation` enabled,
   `usePackageRepositoryOptimizations` disabled).
3. **Private repositories** — registers any sources in
   `chocolatey_private_repositories`.
4. **Preflight** (`tasks/preflight.yml`, tagged `always`) — asserts:
   - Target OS is Windows (`ansible_facts['os_family']`)
   - ansible-core >= 2.20
   - PowerShell >= 5.0 (if fact is available)
   - Each `chocolatey_packages_pinned` entry has `name` and `version`
   - Each `chocolatey_private_repositories` entry has `name`, `url`,
     and `enabled`
5. **Pinned packages** — installs and pins packages in
   `chocolatey_packages_pinned`.
6. **Service stop** — stops any services listed in
   `chocolatey_services` (skipped if undefined).
7. **Uninstall** (`tasks/uninstall.yml`) — removes packages in
   `chocolatey_remove_packages` and clears their cache entries.
8. **Bulk install** — installs all packages in `chocolatey_packages`.
9. **Checksum-ignored install** — installs each package in
   `chocolatey_packages_ignore_checksums` with `--ignore-checksums`.
10. **MSU packages** — installs MSU packages under SYSTEM elevation.
11. **Upgrade all** — runs `choco upgrade all`, skipping packages in
    `chocolatey_upgrade_except` and all `chocolatey_packages_ignore_checksums`
    entries. Uses `win_shell` (PowerShell) when an except list is present —
    `win_command` strips the double quotes that choco's `--except` parser
    requires. Respects pinning unless `win_upgrade_pinned_packages=true`.
12. **Checksum-ignored upgrade** — upgrades each package in
    `chocolatey_packages_ignore_checksums` with `--ignore-checksums`.
13. **Service start** — restarts any services stopped in step 6.

---

## Tags

| Tag | Runs |
|---|---|
| `win_chocolatey` | All tasks (default). |
| `preflight` | Prerequisite assertions only. Skip with `--skip-tags preflight`. |
| `pinned` | Pin-packages task only. |
| `win_chocolatey_remove` | Uninstall and cache-clean tasks only. |

---

## Dependencies

None. The role has no Galaxy role dependencies.

Collections required (see [Requirements](#requirements) above):

- `chocolatey.chocolatey`
- `ansible.windows`

---

## Example Playbook

### Basic — install packages defined in group vars

```yaml
- hosts: windows
  roles:
    - role: realtime.win_chocolatey
```

### With private repo and pinned package

```yaml
- hosts: windows
  vars:
    chocolatey_private_repositories:
      - name: internal-choco
        url: https://nexus.example.com/repository/choco/
        enabled: true
        priority: 1

    workstations_chocolatey_packages:
      - git
      - vscode

    workstations_chocolatey_packages_pinned:
      - name: googlechrome
        version: "124.0.6367.60"

  roles:
    - role: realtime.win_chocolatey
```

### Upgrade pinned packages

```bash
ansible-playbook site.yml --extra-vars "win_upgrade_pinned_packages=true"
```

### Run preflight checks only

```bash
ansible-playbook site.yml --tags preflight
```

---

## License

MIT

## Author

Bob Tanner — [Real Time Enterprises, Inc.](https://www.real-time.com)
