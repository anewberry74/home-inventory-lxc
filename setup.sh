#!/bin/bash
set -e

echo "==> Installing system dependencies..."
apt-get update -qq
apt-get install -y software-properties-common
add-apt-repository ppa:deadsnakes/ppa -y
apt-get update -qq
apt-get install -y python3.12 python3.12-venv python3.12-dev nginx build-essential

echo "==> Creating service user..."
id -u inventory &>/dev/null || useradd -r -s /bin/false inventory

echo "==> Setting up app directory..."
mkdir -p /opt/home-inventory/{app,data}
cp -r app/* /opt/home-inventory/app/
cp requirements.txt /opt/home-inventory/

echo "==> Setting up Python virtual environment..."
python3.12 -m venv /opt/home-inventory/venv
/opt/home-inventory/venv/bin/pip install -r /opt/home-inventory/requirements.txt

echo "==> Setting permissions..."
chown -R inventory:inventory /opt/home-inventory

echo "==> Installing systemd service..."
cp systemd/home-inventory.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable home-inventory
systemctl start home-inventory

echo "==> Configuring nginx..."
cp nginx/default.conf /etc/nginx/sites-available/home-inventory
ln -sf /etc/nginx/sites-available/home-inventory /etc/nginx/sites-enabled/home-inventory
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

IP=$(hostname -I | awk '{print $1}')
echo ""
echo "Setup complete!"
echo "App is running at: http://$IP"
