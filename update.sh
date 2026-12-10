#!/bin/bash
set -e

echo "==> Pulling latest changes..."
git pull origin main

echo "==> Updating app files..."
cp -r app/* /opt/home-inventory/app/

echo "==> Updating dependencies..."
/opt/home-inventory/venv/bin/pip install --quiet -r requirements.txt

echo "==> Restarting service..."
systemctl restart home-inventory

echo "Update complete."
