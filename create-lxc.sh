#!/bin/bash
set -e

# ── Configuration ─────────────────────────────────────────────
CT_ID=105
HOSTNAME="home-inventory"
CORES=1
MEMORY=1024
SWAP=512
DISK="disk2:4"
BRIDGE="vmbr0"
TEMPLATE="ubuntu-26.10-standard_26.10-1_amd64.tar.zst"
STORAGE="local"
REPO="https://github.com/anewberry74/home-inventory-lxc.git"
# ──────────────────────────────────────────────────────────────

TEMPLATE_PATH="${STORAGE}:vztmpl/${TEMPLATE}"

echo "==> Checking for LXC template..."
if ! pveam list ${STORAGE} | grep -q "${TEMPLATE}"; then
    echo "==> Downloading ${TEMPLATE}..."
    pveam download ${STORAGE} ${TEMPLATE}
else
    echo "    Template already exists, skipping download."
fi

echo "==> Creating LXC container ${CT_ID}..."
pct create ${CT_ID} ${TEMPLATE_PATH} \
    --hostname ${HOSTNAME} \
    --cores ${CORES} \
    --memory ${MEMORY} \
    --swap ${SWAP} \
    --rootfs ${DISK} \
    --net0 name=eth0,bridge=${BRIDGE},ip=dhcp,firewall=1 \
    --unprivileged 1 \
    --features nesting=1 \
    --onboot 1

echo "==> Starting container..."
pct start ${CT_ID}

echo "==> Waiting for container to boot..."
sleep 5

echo "==> Setting root password..."
read -s -p "Enter root password for the LXC: " CT_PASSWORD
echo
pct exec ${CT_ID} -- bash -c "echo 'root:${CT_PASSWORD}' | chpasswd"

echo "==> Installing git..."
pct exec ${CT_ID} -- bash -c "apt-get update -qq && apt-get install -y git"

echo "==> Cloning repo..."
pct exec ${CT_ID} -- bash -c "git clone ${REPO} /root/home-inventory-lxc"

echo "==> Running setup..."
pct exec ${CT_ID} -- bash -c "cd /root/home-inventory-lxc && bash setup.sh"

IP=$(pct exec ${CT_ID} -- hostname -I | awk '{print $1}')
echo ""
echo "Done! Home Inventory is running at: http://${IP}"
echo "SSH: ssh root@${IP}"
