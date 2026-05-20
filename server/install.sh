#!/bin/bash
set -e

# DevVPN — Server Setup
# Run on your VPS: sudo bash install.sh

if [ "$EUID" -ne 0 ]; then
    echo "Run as root: sudo bash install.sh"
    exit 1
fi

echo "=== DevVPN Server Setup ==="

# Detect OS
if [ -f /etc/debian_version ]; then
    apt update && apt install -y wireguard iptables
elif [ -f /etc/redhat-release ]; then
    yum install -y epel-release
    yum install -y wireguard-tools iptables
else
    echo "Unsupported OS. Install WireGuard manually."
    exit 1
fi

# Enable IP forwarding
cat > /etc/sysctl.d/99-wireguard.conf <<EOF
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
EOF
sysctl -p /etc/sysctl.d/99-wireguard.conf

echo ""
echo "WireGuard installed successfully."
echo ""
echo "Next steps:"
echo "  1. Generate configs: python tools/generate_configs.py"
echo "  2. Copy server config to this VPS:"
echo "     scp server_deploy/wg0-XX.conf root@this-server:/etc/wireguard/wg0.conf"
echo "  3. Start WireGuard:"
echo "     systemctl enable --now wg-quick@wg0"
echo "  4. Verify:"
echo "     wg show"
