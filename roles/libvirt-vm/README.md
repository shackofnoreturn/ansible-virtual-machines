# Libvirt VM lifecycle

Manages headless Debian 13 generic-cloud VMs on a remote libvirt/QEMU host over SSH using `community.libvirt.virt_install`. The laptop runs Ansible; VM disks, libvirt operations, and image downloads take place on the selected VM host. The guest is initialized with cloud-init, the `shackadmin` account, a static IPv4 address, SSH, `openssh-server`, `qemu-guest-agent`, and automatic root filesystem growth.

The remote host must be reachable over SSH by Ansible and allow privilege escalation. The role installs the required libvirt/QEMU packages, Python bindings, `virt-install`, `qemu-img`, and ISO-generation tools on Fedora/RHEL-family or Debian-family hosts, and ensures `libvirtd` is enabled and running. Set up SSH aliases, `ansible_user`, and become settings in your normal SSH/Ansible configuration. VS Code tasks add the selected host as a temporary inventory entry and prompt for the become password when needed.

## Required variables for creation

| Variable | Purpose |
| --- | --- |
| `vm_name` | Libvirt domain name |
| `vm_admin_password` | Chosen initial password; provide via Ansible Vault or a protected prompt |
| `vm_static_ip` | Static IPv4 address on the selected VM network (without prefix) |
| `vm_gateway` | IPv4 gateway (default `10.0.0.1`) |
| `vm_network_prefix` | Prefix length (default `24`) |
| `vm_dns_servers` | DNS server list (default `10.0.0.5`) |

Optional: `vm_admin_ssh_keys` (list of public keys), `vm_cloud_init_profile` (`docker-swarm` by default, or `standard`), `vm_timezone` (default `Europe/Brussels`), `vm_ssh_allowed_cidrs` and `vm_ssh_allowed_ipv6_cidrs` (default `10.0.0.0/24` and empty), `vm_swarm_node_cidrs` and `vm_swarm_node_ipv6_cidrs` (default `10.0.0.0/24` and empty), `vm_nfs_mount_points` (default `/mnt/nfs/fil-p001` and `/mnt/nfs/fil-p002`), `vm_bridge` (existing host bridge, default `br0`; set to an empty string to use `vm_libvirt_network`), `vm_memory_mb`, `vm_vcpus`, `vm_disk_size_gb`, and `vm_wait_for_ssh`.

The default `docker-swarm` profile installs Docker Engine, Compose V2, Buildx, NFS client tools, and the host firewall/kernel settings needed by Swarm nodes. It does not initialize or join a Swarm, mount NFS exports, or deploy applications. Choose `standard` in the VS Code task (or set `vm_cloud_init_profile: standard`) for the minimal Debian cloud-init configuration.

## Networking

The libvirt VM defaults to the existing host bridge `br0`, placing the guest directly on the LAN when that bridge is connected to it. The default guest gateway is `10.0.0.1` and DNS server is `10.0.0.5`. Ensure `br0` exists on the selected host and is connected to the LAN before creating the VM; this role does not create or configure host bridges. Bridge setup may require moving the host's active NIC into a NetworkManager bridge, which can interrupt remote connectivity, so configure it for your host separately. The role checks that the selected bridge exists and stops before VM disk creation if it does not. Change `vm_bridge` to your actual bridge name if different. Set it to an empty string only when using a libvirt virtual network; libvirt's `default` network is NAT, normally `192.168.122.0/24` with gateway `192.168.122.1`, and cannot provide a `10.0.0.x` LAN address.

The default NAT network's DHCP range commonly includes `192.168.122.2` through `.254`; a manually assigned address within that range can conflict with another DHCP lease. Reserve the address for the VM's MAC or adjust the network's DHCP range before using a static address on NAT.

Cloud-init network configuration uses v1 format and pins the guest interface to a stable MAC address, so it does not depend on Netplan being installed in the Debian cloud image. A VM created previously is not reconfigured by rerunning the create task: it reports the existing domain and skips creation. For a disposable VM, remove and recreate it to apply the corrected seed; preserve its disk and repair networking from the guest console if it contains data.

The guest's `systemd-ssh-generator` AF_VSOCK CID warning is separate from Ethernet configuration and does not explain the missing IP.

The password is hashed using `openssl passwd -6` on the VM host, and Ansible suppresses task output containing secret material. The generated libvirt cloud-init ISO contains the password hash; protect the VM host and its storage accordingly. Never commit the cleartext password or a Vault password.

## Operations

Run `playbook-libvirt-vm-{create,modify,remove,backup,restore}.yml` with `vm_host` set to an SSH alias or hostname in your inventory. The VS Code tasks inject the selected host into a temporary inventory automatically. `modify` changes vCPU and memory; set `vm_resize_disk_gb` (at least 8 GiB) only when expanding the virtual disk. Disk shrinking is not supported; expand the guest partition/filesystem separately. `backup` creates a standalone qcow2 image at `vm_backup_path` on the VM host while the VM is shut down, then restores its prior power state. `restore` expects such a qcow2 file on the VM host, an unused VM name, and a free disk path.

`remove` requires `vm_confirm_name` to exactly match `vm_name`. It removes the domain definition but preserves the disk by default; set `vm_remove_disks: true` to also delete it.
