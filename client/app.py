#!/usr/bin/env python3
"""
DevVPN — Desktop VPN Client
A simple GUI to connect/disconnect WireGuard VPN servers.
"""

import json
import os
import sys
import threading
from pathlib import Path

import customtkinter as ctk

# Resolve paths relative to project root
ROOT = Path(__file__).resolve().parent.parent
SERVERS_FILE = ROOT / "servers.json"
CONFIGS_DIR = ROOT / "configs"

sys.path.insert(0, str(ROOT / "client"))
from wg_manager import WireGuardManager  # noqa: E402


def get_public_ip() -> str:
    """Fetch current public IP to verify VPN is working."""
    try:
        import requests
        resp = requests.get("https://api.ipify.org", timeout=5)
        return resp.text.strip()
    except Exception:
        return "—"


class VPNApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title("DevVPN")
        self.geometry("440x640")
        self.resizable(False, False)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.wg = WireGuardManager(CONFIGS_DIR)
        self.selected_server: dict | None = None
        self.connected = False

        self._build_ui()
        self._load_servers()
        self._refresh_ip()

    # ── UI construction ─────────────────────────────────────────

    def _build_ui(self) -> None:
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(20, 0))

        ctk.CTkLabel(
            hdr, text="DevVPN",
            font=ctk.CTkFont(size=28, weight="bold"),
        ).pack(side="left")

        self.status_dot = ctk.CTkLabel(
            hdr, text="●  Disconnected",
            font=ctk.CTkFont(size=14),
            text_color="#e74c3c",
        )
        self.status_dot.pack(side="right")

        # IP display
        self.ip_label = ctk.CTkLabel(
            self, text="Public IP: checking...",
            font=ctk.CTkFont(size=12),
            text_color="gray",
        )
        self.ip_label.pack(pady=(5, 10))

        # Server list
        self.server_frame = ctk.CTkScrollableFrame(
            self, width=400, height=340,
            label_text="  Select Server",
            label_font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.server_frame.pack(padx=15, pady=5)

        # Connect button
        self.connect_btn = ctk.CTkButton(
            self, text="Connect", width=220, height=48,
            font=ctk.CTkFont(size=18, weight="bold"),
            corner_radius=24,
            command=self._toggle_connection,
            state="disabled",
        )
        self.connect_btn.pack(pady=(20, 5))

        # Info line
        self.info_label = ctk.CTkLabel(
            self, text="Select a server above",
            font=ctk.CTkFont(size=12), text_color="gray",
        )
        self.info_label.pack(pady=(0, 10))

    # ── data ────────────────────────────────────────────────────

    def _load_servers(self) -> None:
        if not SERVERS_FILE.exists():
            self.info_label.configure(text="servers.json not found!")
            return

        with open(SERVERS_FILE) as fh:
            data = json.load(fh)

        self.servers: list[dict] = data["servers"]
        self.server_var = ctk.StringVar(value="")
        available = set(self.wg.available_configs())

        for srv in self.servers:
            code = srv["code"].lower()
            has_conf = code in available

            card = ctk.CTkFrame(
                self.server_frame, corner_radius=10,
                fg_color=("gray85", "gray22"),
            )
            card.pack(fill="x", padx=4, pady=3)

            radio = ctk.CTkRadioButton(
                card,
                text=f"  {srv['flag']}   {srv['name']}",
                font=ctk.CTkFont(size=15),
                variable=self.server_var,
                value=code,
                command=lambda s=srv: self._select_server(s),
            )
            radio.pack(side="left", padx=12, pady=10)

            if not has_conf:
                tag = ctk.CTkLabel(
                    card, text="no config",
                    font=ctk.CTkFont(size=10),
                    text_color="gray",
                )
                tag.pack(side="right", padx=12)

    def _select_server(self, server: dict) -> None:
        self.selected_server = server
        code = server["code"].lower()
        conf = CONFIGS_DIR / f"{code}.conf"

        if conf.exists():
            self.connect_btn.configure(state="normal")
            self.info_label.configure(text=f"Ready: {server['name']}")
        else:
            self.connect_btn.configure(state="disabled")
            self.info_label.configure(
                text=f"Run: python tools/generate_configs.py",
            )

    # ── connection logic ────────────────────────────────────────

    def _toggle_connection(self) -> None:
        if self.connected:
            self._disconnect()
        else:
            self._connect()

    def _connect(self) -> None:
        if not self.selected_server:
            return

        self.connect_btn.configure(state="disabled", text="Connecting...")
        code = self.selected_server["code"].lower()

        def worker() -> None:
            ok, msg = self.wg.connect(code)
            self.after(0, lambda: self._on_connected(ok, msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_connected(self, ok: bool, msg: str) -> None:
        if ok:
            self.connected = True
            self.connect_btn.configure(
                state="normal", text="Disconnect",
                fg_color="#e74c3c", hover_color="#c0392b",
            )
            self.status_dot.configure(
                text="●  Connected", text_color="#2ecc71",
            )
            self.info_label.configure(text=msg)
            self._refresh_ip()
        else:
            self.connect_btn.configure(state="normal", text="Connect")
            self.info_label.configure(text=f"Error: {msg}")

    def _disconnect(self) -> None:
        self.connect_btn.configure(state="disabled", text="Disconnecting...")

        def worker() -> None:
            ok, msg = self.wg.disconnect()
            self.after(0, lambda: self._on_disconnected(ok, msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_disconnected(self, ok: bool, msg: str) -> None:
        self.connected = False
        self.connect_btn.configure(
            state="normal", text="Connect",
            fg_color=("#3B8ED0", "#1F6AA5"),
            hover_color=("#36719F", "#144870"),
        )
        self.status_dot.configure(
            text="●  Disconnected", text_color="#e74c3c",
        )
        self.info_label.configure(
            text="Disconnected" if ok else f"Error: {msg}",
        )
        self._refresh_ip()

    # ── helpers ─────────────────────────────────────────────────

    def _refresh_ip(self) -> None:
        def worker() -> None:
            ip = get_public_ip()
            self.after(0, lambda: self.ip_label.configure(text=f"Public IP: {ip}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_closing(self) -> None:
        if self.connected:
            self.wg.disconnect()
        self.destroy()


def main() -> None:
    app = VPNApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()
