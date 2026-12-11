# Proxmox Debian cloud-init template

This one-time playbook downloads Debian 13's generic cloud image directly on a Proxmox node, imports its disk, resizes it to `proxmox_template_disk_size_gb` (default `20` GiB), attaches a cloud-init drive, and converts it to a VM template. The Debian generic-cloud image supplies cloud-init and SSH; each VM clone gets its own user, password, and static network settings.

The Ansible controller must be able to SSH to `proxmox_cli_host` as an account permitted to run `qm` and download the image. Configure `ansible_user`, SSH keys, and privilege escalation in your protected inventory as appropriate. The playbook will not overwrite an existing VMID: an existing target must already be a cloud-init template.

Set `proxmox_cli_host`, `proxmox_template_vmid`, and `proxmox_template_storage` to values for your node, then run `playbook-proxmox-vm-template.yml`. The default image is Debian 13 Trixie generic-cloud; update the URL and image path together when moving to a newer Debian release.
