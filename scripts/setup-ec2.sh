#!/bin/bash
set -euo pipefail

echo "Updating Amazon Linux packages..."
sudo dnf update -y

echo "Installing Docker and Git..."
sudo dnf install -y docker git

echo "Enabling and starting Docker..."
sudo systemctl enable --now docker

echo "Docker version:"
docker --version

echo "Git version:"
git --version

echo "Setup complete. Log out and back in if you want to use Docker without sudo."
