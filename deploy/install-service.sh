#!/bin/bash
# Install and start the app as a systemd service.
# Usage: bash deploy/install-service.sh BUCKET_NAME
set -e

if [ -z "$1" ]; then
  echo "Usage: bash deploy/install-service.sh BUCKET_NAME"
  exit 1
fi

cd "$(dirname "$0")/.."
sed "s/BUCKET_NAME=BUCKET_NAME/BUCKET_NAME=$1/" deploy/filemanager.service \
  | sudo tee /etc/systemd/system/filemanager.service > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable filemanager
sudo systemctl restart filemanager
sleep 2
sudo systemctl --no-pager status filemanager | head -5
