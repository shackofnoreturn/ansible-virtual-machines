# Ansible Virtual Machines
*Ansible roles and playbooks for QEMU/KVM (libvirt) on Fedora and Proxmox VE.*

## What
**QEMU/KVM and Proxmox VE:**
- Create and modify headless Debian 13 cloud-init virtual machines
- Remove, back up, and restore virtual machines
- Prepare a reusable Proxmox Debian 13 cloud-init template

The existing Proxmox LXC container role is separate and unchanged.


## How
**Terminal:**
Install the required collections and Python dependencies:
```bash
ansible-galaxy collection install -r collections/requirements.yml
python3 -m pip install -r requirements.txt
```

**VS Code:** Open **Terminal → Run Task** (or press `Ctrl+Shift+P` and choose **Tasks: Run Task**), then select the libvirt or Proxmox task. Libvirt tasks prompt for a remote SSH alias or hostname and run on that machine; only Ansible runs on the laptop. The launcher adds the selected host as a temporary inventory entry, so it does not need to be listed in `inventory`. Ensure your SSH config/keys and `ansible_user`/become settings allow access. Remote libvirt tasks ask for the target user's sudo/become password unless that user has passwordless sudo. The libvirt role installs its required virtualization packages on Fedora/RHEL-family and Debian-family hosts. Proxmox VM tasks run API modules from the laptop against the Proxmox API; template preparation connects to the selected Proxmox node over SSH and prompts for become credentials as needed. Tasks prompt for action-specific network, resource, storage, and confirmation inputs; Ansible asks for passwords and token secrets in the terminal with input hidden.

For direct CLI use, target the remote libvirt host using Ansible inventory and `vm_host`. For Proxmox VM operations, use a variable file kept outside version control (preferably Ansible Vault). Example:
```bash
ansible-playbook -i inventory -i 'libvirt-host,' playbook-libvirt-vm-create.yml -e 'vm_host=libvirt-host' -e @/secure/path/my-vm.yml --ask-vault-pass --ask-become-pass
ansible-playbook playbook-proxmox-vm-create.yml -e @/secure/path/my-vm.yml --ask-vault-pass
```

Create that file with `ansible-vault create /secure/path/my-vm.yml`. Set `vm_name`, `vm_admin_password` (your chosen password), `vm_static_ip`, `vm_network_prefix`, `vm_gateway`, and `vm_dns_servers`. For Proxmox, also set `proxmox_api_host`, `proxmox_node`, `proxmox_vm_vmid`, and either API-token credentials or `proxmox_api_password`; provide at least one key in `vm_admin_ssh_keys`. Use a unique static IP on the selected VM network.

Libvirt tasks default to the existing `br0` host bridge so guests can use the normal LAN; ensure `br0` exists and is connected on the selected VM host. The default gateway is `10.0.0.1` and DNS is `10.0.0.5`. If `br0` is named differently on your host, update `vm_bridge`/the VS Code bridge prompt. The libvirt `default` network is still available by setting the bridge to blank, but it is NAT on `192.168.122.0/24`, not the workstation LAN. See the [libvirt networking notes](roles/libvirt-vm/README.md#networking). The guest cloud-init seed pins its interface to a stable MAC and uses network-config v1 for Debian compatibility.

See [roles/libvirt-vm/README.md](roles/libvirt-vm/README.md) and [roles/proxmox-vm/README.md](roles/proxmox-vm/README.md) for provider-specific settings and lifecycle examples. Never put the admin password or Proxmox API secrets in a committed file.

Proxmox provisioning requires a one-time Debian cloud-init template. See [roles/proxmox-vm-template/README.md](roles/proxmox-vm-template/README.md).
