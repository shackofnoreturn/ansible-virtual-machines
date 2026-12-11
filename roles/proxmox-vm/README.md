# Proxmox VM lifecycle

Creates full clones from the Debian 13 cloud-init template managed by [proxmox-vm-template](../proxmox-vm-template/README.md). VM credentials and VM resource/network settings are supplied through the same `vm_*` variables used by the libvirt role. A public SSH key is required to guarantee first-boot SSH access; the chosen password is configured as well. API authentication supports a password or API token; tokens are recommended.

The default user is `shackadmin`; `cipassword` supplies the chosen initial password. A key in `vm_admin_ssh_keys` is required because Debian cloud images may disable SSH password authentication by default. Debian's cloud image includes cloud-init and SSH. Network configuration uses the selected Proxmox bridge and a static IPv4 address, with gateway `10.0.0.1` and DNS server `10.0.0.5` by default. Use HTTPS certificate verification in production (`proxmox_validate_certs: true`); install the Proxmox CA on the controller if needed.

## Operations

Run `playbook-proxmox-vm-{create,modify,remove,backup,restore}.yml`. `modify` updates vCPU, memory, and cloud-init user/network settings. Changes to cloud-init network/password settings take effect on a subsequent cloud-init run/reboot and do not reconfigure a guest that has already completed first boot. Disk topology is deliberately not changed by the update role; the cloned disk size comes from `proxmox_template_disk_size_gb`. The create role updates the cloned VM's network interface to `proxmox_vm_bridge`; that module setting opts into Proxmox's unsafe network-update flag, but does not update disk devices.

`remove` requires `vm_confirm_name` to exactly match `vm_name` and removes the VM's disks. `backup` uses Proxmox's snapshot backup mode and waits for completion; `proxmox_vm_backup_storage` must be a configured Proxmox backup target. `restore` expects the Proxmox volume ID for an existing backup, such as `backup-storage:backup/vzdump-qemu-120-....vma.zst`, and a free `proxmox_vm_vmid`.

Store `proxmox_api_password`, API-token secrets, and `vm_admin_password` only in Ansible Vault or a secure runtime secret source. Tasks that send secrets are marked `no_log`.
