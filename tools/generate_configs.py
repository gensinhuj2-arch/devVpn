#!/usr/bin/env python3
"""
DevVPN — Auto-generate WireGuard configs for all servers.
Creates client configs, server configs, and QR codes for Android.

Usage: python tools/generate_configs.py [--clients N]
"""

import argparse
import base64
import json
import os
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
    from cryptography.hazmat.primitives import serialization
except ImportError:
    sys.exit("Install: pip install cryptography")

try:
    import qrcode
except ImportError:
    qrcode = None
    print("Warning: pip install qrcode[pil] — QR codes will be skipped")

ROOT = Path(__file__).resolve().parent.parent
SERVERS_FILE = ROOT / "servers.json"
CONFIGS_DIR = ROOT / "configs"
QRCODES_DIR = ROOT / "qrcodes"
SERVER_CONFIGS_DIR = ROOT / "server_deploy"


def generate_keypair() -> tuple[str, str]:
    """Generate WireGuard X25519 keypair. Returns (private, public) base64."""
    key = X25519PrivateKey.generate()
    priv = key.private_bytes(
        serialization.Encoding.Raw,
        serialization.PrivateFormat.Raw,
        serialization.NoEncryption(),
    )
    pub = key.public_key().public_bytes(
        serialization.Encoding.Raw,
        serialization.PublicFormat.Raw,
    )
    return base64.b64encode(priv).decode(), base64.b64encode(pub).decode()


def generate_psk() -> str:
    return base64.b64encode(os.urandom(32)).decode()


def build_client_config(
    private_key: str,
    address: str,
    dns: str,
    server_pub: str,
    psk: str,
    endpoint: str,
    allowed_ips: str,
) -> str:
    return (
        f"[Interface]\n"
        f"PrivateKey = {private_key}\n"
        f"Address = {address}\n"
        f"DNS = {dns}\n"
        f"\n"
        f"[Peer]\n"
        f"PublicKey = {server_pub}\n"
        f"PresharedKey = {psk}\n"
        f"Endpoint = {endpoint}\n"
        f"AllowedIPs = {allowed_ips}\n"
        f"PersistentKeepalive = 25\n"
    )


def build_server_config(
    private_key: str,
    address: str,
    port: int,
    peers: list[dict],
) -> str:
    lines = [
        "[Interface]",
        f"PrivateKey = {private_key}",
        f"Address = {address}",
        f"ListenPort = {port}",
        "PostUp = iptables -A FORWARD -i %i -j ACCEPT; "
        "iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE",
        "PostDown = iptables -D FORWARD -i %i -j ACCEPT; "
        "iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE",
    ]
    for peer in peers:
        lines.extend([
            "",
            "[Peer]",
            f"PublicKey = {peer['public_key']}",
            f"PresharedKey = {peer['psk']}",
            f"AllowedIPs = {peer['ip']}/32",
        ])
    return "\n".join(lines) + "\n"


def save_qr(config_text: str, path: Path) -> bool:
    if qrcode is None:
        return False
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(config_text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(str(path))
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="DevVPN config generator")
    parser.add_argument(
        "--clients", type=int, default=1,
        help="Number of client configs per server (default: 1)",
    )
    args = parser.parse_args()

    for d in (CONFIGS_DIR, QRCODES_DIR, SERVER_CONFIGS_DIR):
        d.mkdir(exist_ok=True)

    with open(SERVERS_FILE) as f:
        data = json.load(f)

    print("=== DevVPN Config Generator ===\n")

    for idx, server in enumerate(data["servers"]):
        code = server["code"].lower()
        subnet = idx + 1
        print(f"  {server['flag']}  {server['name']} ({server['endpoint']})")

        srv_priv, srv_pub = generate_keypair()
        server["server_public_key"] = srv_pub

        peers: list[dict] = []

        for ci in range(args.clients):
            cli_priv, cli_pub = generate_keypair()
            psk = generate_psk()
            client_ip = f"10.10.{subnet}.{ci + 2}"
            client_addr = f"{client_ip}/32"

            conf = build_client_config(
                private_key=cli_priv,
                address=client_addr,
                dns=server["dns"],
                server_pub=srv_pub,
                psk=psk,
                endpoint=server["endpoint"],
                allowed_ips=server["allowed_ips"],
            )

            suffix = f"-{ci + 1}" if args.clients > 1 else ""
            conf_path = CONFIGS_DIR / f"{code}{suffix}.conf"
            conf_path.write_text(conf)

            if save_qr(conf, QRCODES_DIR / f"{code}{suffix}.png"):
                print(f"     client config + QR: {code}{suffix}")
            else:
                print(f"     client config: {code}{suffix}")

            peers.append({"public_key": cli_pub, "psk": psk, "ip": client_ip})

        srv_conf = build_server_config(
            private_key=srv_priv,
            address=f"10.10.{subnet}.1/24",
            port=server["port"],
            peers=peers,
        )
        srv_path = SERVER_CONFIGS_DIR / f"wg0-{code}.conf"
        srv_path.write_text(srv_conf)
        print(f"     server config: wg0-{code}.conf")
        print()

    with open(SERVERS_FILE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print("Done!\n")
    print(f"  Client configs → {CONFIGS_DIR}/")
    print(f"  QR codes       → {QRCODES_DIR}/")
    print(f"  Server configs → {SERVER_CONFIGS_DIR}/")
    print()
    print("Deploy server configs:")
    print("  scp server_deploy/wg0-XX.conf root@server:/etc/wireguard/wg0.conf")
    print("  ssh root@server 'systemctl enable --now wg-quick@wg0'")
    print()
    print("Android: open WireGuard app → '+' → Scan QR code")
    print("Desktop: python client/app.py")


if __name__ == "__main__":
    main()
