# Ansible Pull Configuration

This repository sets up a Rust development environment with Fish shell, Rust, Neovim, Tmux, and more, optimized for Linode shared-CPU servers and higher-spec AWS Ubuntu/Debian instances.

## System Requirements
- **OS**: Ubuntu or Debian
- **Minimum Specs**:
  - Linode: 1GB RAM, 25GB storage (tested and recommended)
  - AWS: 2GB RAM, 20GB storage (e.g., t3.small or better) for reliable performance
- **Network**: Open outbound access for repo and tool downloads

## Quick Start
On a fresh Linode or AWS Ubuntu/Debian server:
```bash
apt-get update && apt-get install -y ansible git
ansible-galaxy collection install -r requirements.yml
ansible-pull -U <THIS_REPO_URL> -C main -e developer_user=<DEVELOPER_USER>
```

The playbook disables root SSH login by default and allows only SSH through UFW. Ensure the developer account already has working SSH key access before running it. Configure the SSH port and additional inbound ports with extra variables when needed:

```bash
ansible-pull -U <THIS_REPO_URL> -C main \
  -e developer_user=<DEVELOPER_USER> \
  -e common_ssh_port=22 \
  -e 'common_ufw_allowed_tcp_ports=[80,443]'
```

## What Gets Installed

### Core Development Tools
- **Fish Shell** with custom configuration
- **Starship** prompt with custom theme
- **Rust** (stable toolchain) via rustup
- **Build essentials** and common development tools

### Neovim Setup
- Neovim built from the configured source revision
- Custom Neovim configuration from [termux-nvim](https://github.com/uberbalogun/termux-nvim)
- Mason plugins:
  - `stylua` - Lua formatter
  - `codelldb` - Debug adapter for LLDB
  - `lua-language-server` - LSP for Lua
  - `rust-analyzer` - LSP for Rust

### Tmux Configuration
- Custom prefix: `Ctrl-a`
- Mouse support enabled
- Plugins:
  - `tmux-sensible` - Basic tmux settings
  - `tmux-resurrect` - Save/restore sessions
  - `tmux-continuum` - Automatic save/restore
  - `tmux-floax` - Floating terminal
  - `tmux-sessionx` - Session manager
  - Dracula theme

## Usage Guide

### Fish Shell
- Fish is set as the default shell
- Custom aliases and environment variables configured
- Starship prompt enabled with Git and Rust indicators

### Neovim
The Neovim configuration comes from [termux-nvim](https://github.com/uberbalogun/termux-nvim). Refer to that repository for detailed keybindings and features.

Key features include:
- Full Rust development environment with rust-analyzer
- Debug support with codelldb
- Code completion with nvim-cmp
- Git integration
- Smart code folding with nvim-ufo
  - `<space>ft` - Toggle code folding
  - Automatic fold detection using treesitter
  - Visual fold column indicator

### Tmux

#### Basic Commands
- `Ctrl-a` - Prefix key (instead of default `Ctrl-b`)
- `Prefix + c` - Create new window
- `Prefix + ,` - Rename window
- `Prefix + w` - List windows
- `Prefix + &` - Kill window

#### Plugin Features

**Tmux Sessionx** (`Prefix + o`):
- Quick session switcher
- Fuzzy finding for sessions
- Integrated with zoxide for smart directory jumping
- Window dimensions: 85% height, 75% width
- Default projects path: `~/projects`

**Tmux Floax** (`Prefix + f`):
- Creates floating terminal windows
- Window dimensions: 85% height, 75% width
- Use it to run cargo check without leaving your editor or view logs while keeping your main workspace open, among other use cases

**Session Management**:
- Sessions are automatically saved every 15 minutes
- Sessions are automatically restored when tmux starts
- `Prefix + Ctrl-s` - Save session manually
- `Prefix + Ctrl-r` - Restore session manually

## Customization

### Adding New Tools
1. Add or update a focused task file under `roles/dev-tools/tasks/`
2. Include it from `roles/dev-tools/tasks/main.yml` when appropriate
3. Add or update role defaults and tests
4. Run the local validation checks
5. Push changes to your repository
6. Run ansible-pull again on target servers

### Updating Configurations
1. For Neovim: Update your configuration in the [termux-nvim](https://github.com/uberbalogun/termux-nvim) repository
2. For Tmux/Fish: Edit the respective task file under `roles/dev-tools/tasks/`
3. Push changes and re-run ansible-pull

## Troubleshooting

If you encounter issues:

1. **Neovim Plugins**: 
   ```bash
   # Manually install Mason plugins
   nvim --headless -c "MasonInstall stylua codelldb lua-language-server rust-analyzer" -c qall
   ```

2. **Tmux Plugins**:
   ```bash
   # Manually install plugins
   ~/.tmux/plugins/tpm/bin/install_plugins
   ```

3. **Fish Shell**:
   ```bash
   # Verify Fish is default shell
   echo $SHELL
   # Change default shell if needed
   chsh -s /usr/bin/fish
   ```

## Adding New Servers

1. Ensure the server has internet access
2. Install ansible and git
3. Run the ansible-pull command with the existing non-root account, for example:
   ```bash
   ansible-pull -U <THIS_REPO_URL> -C main -e developer_user=<DEVELOPER_USER>
   ```
4. The server will automatically configure itself based on the playbook

For any issues or feature requests, please open an issue in the repository.

## Development and Validation

Install the Ansible and Python development dependencies before running the playbook or test suite:

```bash
python -m pip install -r requirements-dev.txt
ansible-galaxy collection install -r requirements.yml
```

Run the local quality checks:

```bash
ansible-playbook --syntax-check local.yml
ansible-lint .
yamllint .
```

External Git repositories are pinned to immutable commits in
`roles/dev-tools/defaults/main.yml`. Update those pins deliberately, verify the
upstream release, and run the full Molecule suite before deploying.

The project includes a Molecule scenario with Ansible verification and a standalone Testinfra suite. Run the full disposable-container suite with:

```bash
molecule test
```

The suite verifies SSH configuration, UFW, Fail2ban, developer-user ownership, installed tools, and second-run idempotency. Test security changes on a disposable Ubuntu/Debian instance before applying them to a production server.

## Security and Recovery

- The developer account must already have working SSH key access before provisioning.
- Root SSH login is disabled by default.
- SSH configuration is validated and backed up before reload.
- UFW allows SSH by default and accepts additional TCP/UDP ports through variables.
- Keep an existing administrative session open while changing SSH or firewall settings.
- If access is lost, use the provider console to restore the previous SSH configuration and disable UFW.

## Troubleshooting

### AWS crashes

If the playbook fails on AWS:
        Use a t3.small (2GB RAM) or larger instance—1GB may throttle during builds.
        Ensure 20GB+ free storage (df -h).
        Check security groups allow outbound HTTPS (port 443).
        Run with -vvv for debug logs: ansible-pull -U <YOUR_REPO_URL> -C main -e developer_user=<DEVELOPER_USER> -vvv > log.txt 2>&1.
