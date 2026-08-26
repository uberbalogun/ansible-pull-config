def test_ssh_configuration(host):
    dropin = host.file("/etc/ssh/sshd_config.d/99-ansible-hardening.conf")
    assert dropin.exists
    assert dropin.user == "root"
    assert "Port 22" in dropin.content_string
    assert "PermitRootLogin no" in dropin.content_string
    assert "PasswordAuthentication no" in dropin.content_string
    assert host.run("sshd -t").rc == 0


def test_firewall_allows_ssh(host):
    result = host.run("ufw status")
    assert result.rc == 0
    assert "Status: active" in result.stdout
    assert "22/tcp" in result.stdout


def test_fail2ban_is_enabled_and_running(host):
    fail2ban = host.service("fail2ban")
    assert fail2ban.is_enabled
    assert fail2ban.is_running


def test_developer_user_and_ownership(host):
    user = host.user("molecule")
    assert user.exists
    assert user.shell == "/usr/bin/fish"

    config = host.file("/home/molecule/.config/fish/config.fish")
    assert config.exists
    assert config.user == "molecule"
    assert config.group == "molecule"


def test_development_tools_are_installed(host):
    for command in ("fish", "starship", "rustc", "cargo", "nvim", "tmux"):
        assert host.exists(command), f"{command} is not installed"


def test_mason_packages_are_installed(host):
    for package in ("stylua", "codelldb", "lua-language-server", "rust-analyzer"):
        path = f"/home/molecule/.local/share/nvim/mason/packages/{package}"
        assert host.file(path).exists
