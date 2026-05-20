# DevVPN

Personal VPN on WireGuard. Desktop client with GUI + Web UI + Android (QR).

---

## Полная инструкция: от нуля до работающего VPN

### Что нужно

| Что | Зачем |
|-----|-------|
| **VPS** (виртуальный сервер) | Будет работать как VPN-сервер. Нужен хотя бы 1 |
| **Python 3.10+** на твоём ПК | Для генерации конфигов и запуска GUI/Web клиента |
| **ПК** (Linux / macOS / Windows) | Для подключения к VPN |
| **Android** (опционально) | Подключение через QR-код |

---

### Шаг 0. Арендуй VPS

Тебе нужен сервер (VPS) в нужной стране. Подойдёт любой провайдер:

| Провайдер | Минимум | Комментарий |
|-----------|---------|-------------|
| [Hetzner](https://hetzner.cloud) | ~€4/мес | Германия, Финляндия, США |
| [DigitalOcean](https://digitalocean.com) | $4/мес | Нидерланды, Германия, США и др. |
| [Vultr](https://vultr.com) | $3.50/мес | 30+ локаций |
| [Aeza](https://aeza.net) | ₽150/мес | Нидерланды, Германия и др. (оплата рублями) |

**Минимальные требования к VPS:**
- OS: **Ubuntu 22.04** (или Debian 11+)
- RAM: 512 MB хватит
- Трафик: безлимит или от 1 TB

После покупки у тебя будет:
- IP-адрес сервера (например `185.100.50.25`)
- Логин `root` и пароль или SSH-ключ

---

### Шаг 1. Склонируй проект на свой ПК

```bash
git clone https://github.com/gensinhuj2-arch/devVpn.git
cd devVpn
```

---

### Шаг 2. Установи Python-зависимости на ПК

```bash
pip install -r requirements.txt
```

Что ставится:
- `cryptography` — генерация WireGuard-ключей (X25519)
- `qrcode` + `Pillow` — QR-коды для Android
- `flask` — Web UI
- `customtkinter` — Desktop GUI
- `requests` — проверка публичного IP

---

### Шаг 3. Укажи IP своего VPS в `servers.json`

Открой `servers.json` и замени `"endpoint"` на реальный IP:порт твоего VPS.

**Пример — один сервер в Нидерландах:**
```json
{
  "servers": [
    {
      "name": "Netherlands",
      "code": "NL",
      "flag": "🇳🇱",
      "endpoint": "185.100.50.25:51820",
      "port": 51820,
      "dns": "1.1.1.1, 1.0.0.1",
      "allowed_ips": "0.0.0.0/0, ::/0",
      "server_public_key": ""
    }
  ]
}
```

Можешь оставить несколько серверов, если у тебя несколько VPS.
Удали серверы, для которых нет VPS — они будут лишними.

---

### Шаг 4. Сгенерируй все конфиги

```bash
python tools/generate_configs.py
```

Что произойдёт:
- Создадутся **клиентские конфиги** в `configs/` (например `nl.conf`)
- Создадутся **QR-коды** в `qrcodes/` (например `nl.png`) — для Android
- Создадутся **серверные конфиги** в `server_deploy/` (например `wg0-nl.conf`)
- В `servers.json` запишутся сгенерированные публичные ключи

Если нужно несколько клиентов (ПК + телефон + друг):
```bash
python tools/generate_configs.py --clients 3
# Создаст nl-1.conf, nl-2.conf, nl-3.conf + QR-коды для каждого
```

---

### Шаг 5. Настрой WireGuard на VPS

Подключись к серверу по SSH:

```bash
ssh root@185.100.50.25
```

#### 5.1. Установи WireGuard на сервере

```bash
apt update && apt install -y wireguard
```

#### 5.2. Включи IP forwarding

```bash
echo "net.ipv4.ip_forward = 1" >> /etc/sysctl.conf
sysctl -p
```

#### 5.3. Скопируй серверный конфиг

С твоего ПК (не с VPS!) выполни:

```bash
scp server_deploy/wg0-nl.conf root@185.100.50.25:/etc/wireguard/wg0.conf
```

#### 5.4. Проверь конфиг на сервере (опционально)

На VPS:
```bash
cat /etc/wireguard/wg0.conf
```

Должно быть что-то вроде:
```
[Interface]
PrivateKey = <ключ>
Address = 10.10.1.1/24
ListenPort = 51820
PostUp = iptables -A FORWARD -i %i -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i %i -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

[Peer]
PublicKey = <ключ клиента>
PresharedKey = <ключ>
AllowedIPs = 10.10.1.2/32
```

> **Важно:** Если сетевой интерфейс VPS не `eth0`, замени `eth0` на правильное имя.
> Узнай командой: `ip route | grep default` — будет что-то вроде `default via ... dev ens3`.

#### 5.5. Запусти WireGuard

```bash
systemctl enable --now wg-quick@wg0
```

#### 5.6. Проверь, что работает

```bash
wg show
```

Должно показать интерфейс `wg0` с ключом и портом 51820. Пиров пока нет — это нормально, они появятся после подключения клиента.

#### 5.7. Открой порт в фаерволе (если используется)

```bash
ufw allow 51820/udp    # если используешь ufw
```

Или в панели провайдера — открой порт **51820 UDP**.

---

### Шаг 6. Подключись с ПК

#### Вариант A: через Web UI (рекомендуется, работает везде)

```bash
python client/web_app.py
```

Откроется на http://localhost:5000. Там:
1. Выбери сервер из списка
2. Нажми **Connect**
3. Проверь — IP должен измениться

> **Требуется WireGuard на ПК!** Web UI вызывает `wg-quick` для подключения.

#### Вариант B: через Desktop GUI

```bash
python client/app.py
```

Тоже самое, но в нативном окне. Нужен `tkinter`.

#### Вариант C: без GUI, напрямую через WireGuard

Установи WireGuard на ПК:

| Система | Установка |
|---------|-----------|
| **Ubuntu/Debian** | `sudo apt install wireguard` |
| **macOS** | `brew install wireguard-tools` или [скачай приложение](https://apps.apple.com/us/app/wireguard/id1451685025) |
| **Windows** | [Скачай WireGuard](https://www.wireguard.com/install/) |

Подключись:

```bash
# Linux / macOS:
sudo wg-quick up configs/nl.conf

# Проверь IP:
curl https://api.ipify.org
# → должен показать IP VPS, не твой домашний

# Отключись:
sudo wg-quick down nl
```

На **Windows**: открой WireGuard GUI → Import tunnel → выбери `configs/nl.conf` → нажми Activate.

---

### Шаг 7. Подключи Android

1. Установи [WireGuard для Android](https://play.google.com/store/apps/details?id=com.wireguard.android)
2. Открой приложение → **+** → **Scan from QR code**
3. Отсканируй QR из файла `qrcodes/nl.png`
   - Открой QR через Web UI (кнопка **QR** рядом с сервером)
   - Или открой файл `qrcodes/nl.png` на ПК и покажи телефону
4. Нажми тумблер для подключения

---

### Шаг 8. Убедись, что всё работает

```bash
# На ПК — до подключения:
curl https://api.ipify.org
# → твой реальный IP (например 178.34.56.78)

# На ПК — после подключения:
curl https://api.ipify.org
# → IP VPS (например 185.100.50.25)

# На VPS:
sudo wg show
# → должен показать peer с "latest handshake" < 2 минут назад

# Проверить DNS:
nslookup google.com
# → должен ответить 1.1.1.1 (Cloudflare DNS)
```

На Android: зайди на https://whatismyip.com — должен показать IP VPS.

---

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

## Troubleshooting

| Проблема | Решение |
|----------|---------|
| `wg-quick: command not found` | Установи WireGuard: `sudo apt install wireguard` |
| Не меняется IP после подключения | Проверь `ip_forward` на сервере: `cat /proc/sys/net/ipv4/ip_forward` (должно быть `1`) |
| `RTNETLINK answers: Operation not permitted` | Запускай с `sudo` |
| Нет handshake на сервере | Проверь, что порт 51820/UDP открыт в фаерволе VPS |
| QR-код не сканируется | Увеличь масштаб изображения; убедись что камера в фокусе |
| `eth0` не найден на VPS | Замени `eth0` в серверном конфиге на имя интерфейса (узнай через `ip route \| grep default`) |
