#!/usr/bin/env python3
"""Pass typed VS Code task inputs to an Ansible playbook via a private vars file."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


PLAYBOOKS = {
    "playbook-libvirt-vm-create.yml",
    "playbook-libvirt-vm-modify.yml",
    "playbook-libvirt-vm-remove.yml",
    "playbook-libvirt-vm-backup.yml",
    "playbook-libvirt-vm-restore.yml",
    "playbook-proxmox-vm-create.yml",
    "playbook-proxmox-vm-modify.yml",
    "playbook-proxmox-vm-remove.yml",
    "playbook-proxmox-vm-backup.yml",
    "playbook-proxmox-vm-restore.yml",
    "playbook-proxmox-vm-template.yml",
}
REMOTE_HOST_PLAYBOOKS = {
    playbook
    for playbook in PLAYBOOKS
    if playbook.startswith("playbook-libvirt-vm-")
} | {"playbook-proxmox-vm-template.yml"}
BECOME_PASSWORD_PLAYBOOKS = {
    playbook for playbook in PLAYBOOKS if playbook.startswith("playbook-libvirt-vm-")
}


def parse_pair(argument: str) -> tuple[str, str]:
    key, separator, value = argument.partition("=")
    if not separator or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
        raise argparse.ArgumentTypeError("Variables must use KEY=VALUE format.")
    return key, value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("playbook", choices=sorted(PLAYBOOKS))
    parser.add_argument("--target-host")
    parser.add_argument("--var", action="append", type=parse_pair, default=[])
    parser.add_argument("--int-var", action="append", type=parse_pair, default=[])
    parser.add_argument("--bool-var", action="append", type=parse_pair, default=[])
    parser.add_argument("--dns-list", action="append", type=parse_pair, default=[])
    parser.add_argument("--ssh-key", action="append", type=parse_pair, default=[])
    args = parser.parse_args()

    if args.playbook in REMOTE_HOST_PLAYBOOKS and not args.target_host:
        parser.error(f"{args.playbook} requires --target-host.")
    if args.target_host and not re.fullmatch(r"[A-Za-z0-9_.:-]+", args.target_host):
        parser.error("--target-host must be a hostname, SSH alias, or IP address.")

    variables: dict[str, object] = dict(args.var)
    if args.playbook.startswith("playbook-libvirt-vm-"):
        variables["vm_host"] = args.target_host

    for key, value in args.int_var:
        try:
            variables[key] = int(value)
        except ValueError:
            parser.error(f"{key} must be an integer.")

    for key, value in args.bool_var:
        normalized = value.strip().lower()
        if normalized not in {"true", "false"}:
            parser.error(f"{key} must be true or false.")
        variables[key] = normalized == "true"

    for key, value in args.dns_list:
        variables[key] = [server.strip() for server in value.split(",") if server.strip()]

    for key, value in args.ssh_key:
        variables[key] = [value.strip()] if value.strip() else []

    root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="ansible-vm-") as directory:
        vars_path = Path(directory) / "task-vars.json"
        with vars_path.open("w", encoding="utf-8") as vars_file:
            os.fchmod(vars_file.fileno(), 0o600)
            json.dump(variables, vars_file)

        command = [
            str(root / "run-playbook.sh"),
            args.playbook,
        ]
        if args.target_host:
            command.extend(["--inventory", f"{args.target_host},"])
        if args.playbook in BECOME_PASSWORD_PLAYBOOKS:
            command.append("--ask-become-pass")
        command.extend([
            "--extra-vars",
            f"@{vars_path}",
        ])
        return subprocess.run(command, cwd=root, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
