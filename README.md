# realtime.win_chocolatey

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

### Package lists

Variables ending with the suffixes below are automatically discovered from
`hostvars` and merged at runtime, so each inventory group can define its own
list without overwriting another group's list.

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

### Upgrade behaviour

| Variable | Type | Default | Description |
|---|---|---|---|
| `win_upgrade_pinned_packages` | bool | `false` | When `true`, pinned packages are included in the `choco upgrade all` run. Pass via `--extra-vars`. Requires `chocolatey.chocolatey >= 1.6.0` (`ignore_pinned` parameter). |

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
