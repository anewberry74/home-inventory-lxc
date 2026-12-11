# home-inventory-lxc

Home network inventory app deployed directly on a Proxmox LXC — no Docker. Runs FastAPI + SQLite behind nginx, managed by systemd.

Source repo (Docker/dev): [home-inventory](https://github.com/anewberry74/home-inventory)

---

## Requirements

- Proxmox LXC running Ubuntu 26.10
- LXC must have its own IP on your network
- Root or sudo access inside the LXC

---

## First-time Setup

SSH into your Proxmox host and run:

```bash
bash -c "$(curl -fsSL https://raw.githubusercontent.com/anewberry74/home-inventory-lxc/main/create-lxc.sh)"
```

That's it. The script downloads and runs — no cloning needed on the Proxmox host.

The script will:
1. Install Python 3, nginx, and pip
2. Create a dedicated `inventory` service user
3. Copy the app to `/opt/home-inventory/`
4. Set up a Python virtualenv and install dependencies
5. Install and start the systemd service
6. Configure nginx as a reverse proxy on port 80

When done, the app is available at `http://<LXC-IP>`.

---

## Updating

After pulling changes from GitHub:

```bash
cd home-inventory-lxc
git pull origin main
sudo bash update.sh
```

---

## File Structure

```
home-inventory-lxc/
├── app/                        # FastAPI application
│   ├── main.py
│   ├── models.py
│   ├── db_conn.py
│   ├── inventory_api.py
│   ├── inventory_ui.py
│   ├── static/
│   └── templates/
├── nginx/
│   └── default.conf            # Reverse proxy config
├── systemd/
│   └── home-inventory.service  # Systemd unit file
├── setup.sh                    # First-time provisioning
├── update.sh                   # Update and restart
└── requirements.txt
```

---

## Service Management

```bash
# Status
sudo systemctl status home-inventory

# Restart
sudo systemctl restart home-inventory

# Logs
sudo journalctl -u home-inventory -f
```

## Data

The SQLite database is stored at `/opt/home-inventory/data/inventory.db` and is not tracked in git.
