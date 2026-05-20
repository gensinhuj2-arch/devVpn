# DevVPN

Personal VPN on WireGuard. Desktop client with GUI + Android support via QR.

## Architecture

```
DevVPN
├── client/            # VPN clients
│   ├── app.py         # Desktop GUI (customtkinter): server list, Connect/Disconnect
│   ├── web_app.py     # Web UI (Flask): same features, works in browser
│   └── wg_manager.py  # Wraps wg-quick up/down
├── tools/
│   └── generate_configs.py  # Generates client + server configs + QR codes
├── server/
│   ├── install.sh     # WireGuard setup on VPS
│   └── add_client.sh  # Add peer to running server
├── servers.json       # Server definitions (countries, endpoints)
├── configs/           # Generated client .conf files (gitignored)
├── qrcodes/           # Generated QR PNGs for Android (gitignored)
└── server_deploy/     # Generated server configs (gitignored)
```

## Quick Start — PC

```bash
# 1. Clone and install
git clone <repo-url> && cd devVpn
pip install -r requirements.txt

# 2. Edit servers.json — set your server endpoints
#    Example: "endpoint": "123.45.67.89:51820"

# 3. Generate configs (keys + QR codes)
python tools/generate_configs.py

# 4a. Launch Desktop GUI (requires tkinter)
python client/app.py

# 4b. Or launch Web UI (opens in browser, no tkinter needed)
python client/web_app.py
# Open http://localhost:5000
```

Or use launcher:
```bash
chmod +x run.sh generate.sh
./generate.sh   # generate configs
./run.sh         # launch desktop GUI
```

## Server Setup

On each VPS:
```bash
# 1. Install WireGuard
sudo bash server/install.sh

# 2. Copy generated server config
scp server_deploy/wg0-nl.conf root@nl-server:/etc/wireguard/wg0.conf

# 3. Start
sudo systemctl enable --now wg-quick@wg0

# 4. Check
sudo wg show
```

## Android

1. Install [WireGuard for Android](https://play.google.com/store/apps/details?id=com.wireguard.android)
2. Open the app → **+** → **Scan from QR code**
3. Scan the QR from `qrcodes/nl.png` (or any country)
4. Tap the toggle to connect

QR codes are generated automatically by `generate_configs.py`.

## Verify Everything Works

```bash
# Before connecting:
curl https://api.ipify.org
# → shows your real IP

# After connecting (GUI or Android):
curl https://api.ipify.org
# → shows VPN server IP

# On server:
sudo wg show
# → shows active peer with recent handshake
```

## Multiple Clients

```bash
python tools/generate_configs.py --clients 3
# Creates 3 configs per server: nl-1.conf, nl-2.conf, nl-3.conf
# Plus matching QR codes
```

## Add a Server

Edit `servers.json`, add entry:
```json
{
  "name": "Japan",
  "code": "JP",
  "flag": "🇯🇵",
  "endpoint": "jp.your-server.com:51820",
  "port": 51820,
  "dns": "1.1.1.1, 1.0.0.1",
  "allowed_ips": "0.0.0.0/0, ::/0",
  "server_public_key": ""
}
```
Then re-run `python tools/generate_configs.py`.
