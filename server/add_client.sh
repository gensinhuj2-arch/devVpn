#!/bin/bash
set -e

# DevVPN — Add client peer to running WireGuard server
# Usage: sudo bash add_client.sh <client_public_key> <client_ip/32> [preshared_key]

CLIENT_PUB="$1"
CLIENT_IP="$2"
PSK="$3"

if [ -z "$CLIENT_PUB" ] || [ -z "$CLIENT_IP" ]; then
    echo "Usage: sudo bash add_client.sh <client_public_key> <client_ip/32> [preshared_key]"
    echo ""
    echo "Example:"
    echo "  sudo bash add_client.sh abc123pubkey= 10.10.1.2/32 presharedkey="
    exit 1
fi

if [ "$EUID" -ne 0 ]; then
    echo "Run as root: sudo bash add_client.sh ..."
    exit 1
fi

if [ -n "$PSK" ]; then
    PSK_FILE=$(mktemp)
    echo "$PSK" > "$PSK_FILE"
    wg set wg0 peer "$CLIENT_PUB" preshared-key "$PSK_FILE" allowed-ips "$CLIENT_IP"
    rm -f "$PSK_FILE"
else
    wg set wg0 peer "$CLIENT_PUB" allowed-ips "$CLIENT_IP"
fi

# Save to config so it persists across restarts
wg-quick save wg0 2>/dev/null || true

echo "Client added successfully:"
echo "  Public key: $CLIENT_PUB"
echo "  IP: $CLIENT_IP"
echo ""
wg show wg0
