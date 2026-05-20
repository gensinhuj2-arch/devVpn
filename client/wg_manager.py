"""WireGuard connection manager — wraps wg-quick for connect/disconnect."""

import subprocess
import platform
from pathlib import Path


class WireGuardManager:
    def __init__(self, configs_dir: Path) -> None:
        self.configs_dir = configs_dir
        self.active_interface: str | None = None

    # ── public API ──────────────────────────────────────────────

    def connect(self, server_code: str) -> tuple[bool, str]:
        config_path = self.configs_dir / f"{server_code}.conf"
        if not config_path.exists():
            return False, f"Config not found: {config_path}"

        if self.active_interface:
            self.disconnect()

        try:
            cmd = self._up_cmd(str(config_path))
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=15,
            )
            if result.returncode == 0:
                self.active_interface = server_code
                return True, f"Connected to {server_code}"
            return False, result.stderr.strip() or "Unknown error"
        except subprocess.TimeoutExpired:
            return False, "Connection timed out"
        except FileNotFoundError:
            return False, "wg-quick not found. Install WireGuard first."
        except PermissionError:
            return False, "Permission denied. Run with sudo / admin."
        except OSError as exc:
            return False, str(exc)

    def disconnect(self) -> tuple[bool, str]:
        if not self.active_interface:
            return True, "Already disconnected"

        try:
            cmd = self._down_cmd(self.active_interface)
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=10,
            )
            self.active_interface = None
            if result.returncode == 0:
                return True, "Disconnected"
            return False, result.stderr.strip() or "Unknown error"
        except OSError as exc:
            self.active_interface = None
            return False, str(exc)

    def is_connected(self) -> bool:
        return self.active_interface is not None

    def status(self) -> str:
        try:
            result = subprocess.run(
                self._sudo("wg", "show"),
                capture_output=True, text=True, timeout=5,
            )
            return result.stdout.strip() if result.returncode == 0 else ""
        except OSError:
            return ""

    def available_configs(self) -> list[str]:
        return sorted(
            p.stem for p in self.configs_dir.glob("*.conf")
        )

    # ── internals ───────────────────────────────────────────────

    @staticmethod
    def _sudo(*args: str) -> list[str]:
        if platform.system() != "Windows":
            return ["sudo", *args]
        return list(args)

    def _up_cmd(self, config_path: str) -> list[str]:
        return self._sudo("wg-quick", "up", config_path)

    def _down_cmd(self, interface: str) -> list[str]:
        return self._sudo("wg-quick", "down", interface)
