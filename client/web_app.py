#!/usr/bin/env python3
"""
DevVPN — Web-based VPN client.
Fallback for systems without tkinter. Also works as a management panel.

Usage: python client/web_app.py
Open: http://localhost:5000
"""

import json
import os
import sys
import base64
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request

ROOT = Path(__file__).resolve().parent.parent
CONFIGS_DIR = ROOT / "configs"
QRCODES_DIR = ROOT / "qrcodes"
SERVERS_FILE = ROOT / "servers.json"

sys.path.insert(0, str(ROOT / "client"))
from wg_manager import WireGuardManager  # noqa: E402

app = Flask(__name__)
wg = WireGuardManager(CONFIGS_DIR)

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DevVPN</title>
<style>
  :root { --bg: #0f0f1a; --card: #1a1a2e; --accent: #3b82f6; --green: #22c55e; --red: #ef4444; --text: #e2e8f0; --muted: #94a3b8; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; display: flex; justify-content: center; padding: 30px 15px; }
  .container { width: 100%; max-width: 460px; }
  .header { text-align: center; margin-bottom: 25px; }
  .header h1 { font-size: 2rem; margin-bottom: 4px; }
  .status { font-size: 0.95rem; color: var(--muted); }
  .status.connected { color: var(--green); }
  .status .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; background: var(--red); }
  .status.connected .dot { background: var(--green); }
  .ip-bar { text-align: center; font-size: 0.85rem; color: var(--muted); margin-bottom: 20px; }
  .server-list { display: flex; flex-direction: column; gap: 8px; margin-bottom: 25px; }
  .server-card { background: var(--card); border: 2px solid transparent; border-radius: 12px; padding: 14px 18px; cursor: pointer; display: flex; align-items: center; justify-content: space-between; transition: border-color 0.2s, transform 0.1s; }
  .server-card:hover { border-color: var(--accent); transform: translateY(-1px); }
  .server-card.selected { border-color: var(--accent); background: #1e293b; }
  .server-card .info { display: flex; align-items: center; gap: 12px; }
  .server-card .flag { font-size: 1.6rem; }
  .server-card .name { font-size: 1.05rem; font-weight: 500; }
  .server-card .tag { font-size: 0.75rem; color: var(--muted); background: #2a2a3e; padding: 2px 8px; border-radius: 6px; }
  .server-card .qr-btn { background: none; border: 1px solid var(--muted); color: var(--muted); border-radius: 6px; padding: 4px 10px; font-size: 0.8rem; cursor: pointer; transition: all 0.2s; }
  .server-card .qr-btn:hover { border-color: var(--accent); color: var(--accent); }
  .connect-btn { display: block; width: 100%; padding: 16px; border: none; border-radius: 14px; font-size: 1.15rem; font-weight: 600; cursor: pointer; transition: all 0.2s; }
  .connect-btn.connect { background: var(--accent); color: white; }
  .connect-btn.connect:hover { background: #2563eb; }
  .connect-btn.disconnect { background: var(--red); color: white; }
  .connect-btn.disconnect:hover { background: #dc2626; }
  .connect-btn:disabled { opacity: 0.5; cursor: not-allowed; }
  .msg { text-align: center; font-size: 0.9rem; color: var(--muted); margin-top: 12px; min-height: 1.4em; }
  .msg.error { color: var(--red); }
  .modal-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.7); z-index: 100; justify-content: center; align-items: center; }
  .modal-overlay.active { display: flex; }
  .modal { background: var(--card); border-radius: 16px; padding: 30px; text-align: center; max-width: 360px; }
  .modal img { max-width: 280px; margin: 15px 0; border-radius: 8px; }
  .modal .close { margin-top: 10px; background: var(--accent); border: none; color: white; padding: 8px 24px; border-radius: 8px; cursor: pointer; font-size: 0.95rem; }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>DevVPN</h1>
    <div class="status" id="status"><span class="dot"></span>Disconnected</div>
  </div>
  <div class="ip-bar" id="ip-bar">Public IP: checking...</div>
  <div class="server-list" id="servers"></div>
  <button class="connect-btn connect" id="connectBtn" disabled onclick="toggleConnection()">Connect</button>
  <div class="msg" id="msg">Select a server</div>
</div>
<div class="modal-overlay" id="qrModal" onclick="this.classList.remove('active')">
  <div class="modal" onclick="event.stopPropagation()">
    <h3 id="qrTitle">QR Code</h3>
    <img id="qrImg" src="" alt="QR">
    <p style="font-size:0.85rem;color:var(--muted)">Scan with WireGuard app on Android</p>
    <button class="close" onclick="document.getElementById('qrModal').classList.remove('active')">Close</button>
  </div>
</div>
<script>
let selected = null;
let connected = false;

async function init() {
  const resp = await fetch('/api/servers');
  const data = await resp.json();
  const container = document.getElementById('servers');
  data.servers.forEach(s => {
    const card = document.createElement('div');
    card.className = 'server-card';
    card.dataset.code = s.code.toLowerCase();
    card.innerHTML = `
      <div class="info">
        <span class="flag">${s.flag}</span>
        <span class="name">${s.name}</span>
        ${s.has_config ? '' : '<span class="tag">no config</span>'}
      </div>
      ${s.has_qr ? `<button class="qr-btn" onclick="event.stopPropagation();showQR('${s.code.toLowerCase()}','${s.name}')">QR</button>` : ''}
    `;
    card.onclick = () => selectServer(card, s);
    container.appendChild(card);
  });
  refreshIP();
}

function selectServer(card, server) {
  document.querySelectorAll('.server-card').forEach(c => c.classList.remove('selected'));
  card.classList.add('selected');
  selected = server;
  const btn = document.getElementById('connectBtn');
  btn.disabled = !server.has_config;
  document.getElementById('msg').textContent = server.has_config ? `Ready: ${server.name}` : 'No config. Run generate_configs.py';
  document.getElementById('msg').className = 'msg';
}

async function toggleConnection() {
  if (connected) await disconnect();
  else await doConnect();
}

async function doConnect() {
  if (!selected) return;
  const btn = document.getElementById('connectBtn');
  btn.disabled = true; btn.textContent = 'Connecting...';
  document.getElementById('msg').textContent = `Connecting to ${selected.name}...`;
  document.getElementById('msg').className = 'msg';
  try {
    const resp = await fetch('/api/connect', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({code: selected.code.toLowerCase()}) });
    const data = await resp.json();
    if (data.ok) {
      connected = true;
      btn.textContent = 'Disconnect';
      btn.className = 'connect-btn disconnect';
      btn.disabled = false;
      document.getElementById('status').className = 'status connected';
      document.getElementById('status').innerHTML = '<span class="dot"></span>Connected';
      document.getElementById('msg').textContent = data.message;
      refreshIP();
    } else {
      btn.textContent = 'Connect'; btn.disabled = false;
      document.getElementById('msg').textContent = data.message;
      document.getElementById('msg').className = 'msg error';
    }
  } catch(e) {
    btn.textContent = 'Connect'; btn.disabled = false;
    document.getElementById('msg').textContent = 'Connection error';
    document.getElementById('msg').className = 'msg error';
  }
}

async function disconnect() {
  const btn = document.getElementById('connectBtn');
  btn.disabled = true; btn.textContent = 'Disconnecting...';
  try {
    const resp = await fetch('/api/disconnect', { method: 'POST' });
    const data = await resp.json();
    connected = false;
    btn.textContent = 'Connect';
    btn.className = 'connect-btn connect';
    btn.disabled = false;
    document.getElementById('status').className = 'status';
    document.getElementById('status').innerHTML = '<span class="dot"></span>Disconnected';
    document.getElementById('msg').textContent = data.ok ? 'Disconnected' : data.message;
    refreshIP();
  } catch(e) {
    btn.textContent = 'Disconnect'; btn.disabled = false;
  }
}

async function refreshIP() {
  try {
    const resp = await fetch('/api/ip');
    const data = await resp.json();
    document.getElementById('ip-bar').textContent = `Public IP: ${data.ip}`;
  } catch(e) {}
}

function showQR(code, name) {
  document.getElementById('qrTitle').textContent = `${name} — QR Code`;
  document.getElementById('qrImg').src = `/api/qr/${code}`;
  document.getElementById('qrModal').classList.add('active');
}

init();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/api/servers")
def api_servers():
    with open(SERVERS_FILE) as fh:
        data = json.load(fh)
    available = set(wg.available_configs())
    result = []
    for srv in data["servers"]:
        code = srv["code"].lower()
        result.append({
            "name": srv["name"],
            "code": srv["code"],
            "flag": srv["flag"],
            "has_config": code in available,
            "has_qr": (QRCODES_DIR / f"{code}.png").exists(),
        })
    return jsonify(servers=result)


@app.route("/api/connect", methods=["POST"])
def api_connect():
    body = request.get_json(force=True)
    code = body.get("code", "")
    ok, msg = wg.connect(code)
    return jsonify(ok=ok, message=msg)


@app.route("/api/disconnect", methods=["POST"])
def api_disconnect():
    ok, msg = wg.disconnect()
    return jsonify(ok=ok, message=msg)


@app.route("/api/ip")
def api_ip():
    try:
        import requests as req
        resp = req.get("https://api.ipify.org", timeout=5)
        return jsonify(ip=resp.text.strip())
    except Exception:
        return jsonify(ip="—")


@app.route("/api/qr/<code>")
def api_qr(code: str):
    path = QRCODES_DIR / f"{code}.png"
    if not path.exists():
        return "Not found", 404
    return app.response_class(
        path.read_bytes(),
        mimetype="image/png",
    )


def main() -> None:
    print("DevVPN Web UI: http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)


if __name__ == "__main__":
    main()
