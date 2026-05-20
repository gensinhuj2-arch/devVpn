# DevVPN — Свой личный VPN за 30 минут

Это приложение позволяет тебе сделать **свой собственный VPN** — без подписок, без ограничений, полностью под твоим контролем.

Работает на ПК (Windows, Linux, macOS) и Android.

---

## Что такое VPN простыми словами?

VPN — это как тоннель между твоим компьютером и сервером в другой стране.
Когда ты подключаешься к VPN, весь твой интернет-трафик идёт через этот сервер.
Сайты видят IP-адрес сервера, а не твой настоящий.

**Что нужно для работы DevVPN:**
1. **Сервер (VPS)** — удалённый компьютер, который будет твоим VPN-сервером. Есть бесплатные варианты!
2. **Твой ПК** — для настройки и подключения
3. **Телефон (необязательно)** — для VPN на Android

---

## Шаг 1. Получи сервер (VPS)

VPS — это компьютер в интернете, который ты арендуешь. На нём будет работать VPN.

### Бесплатный вариант: Oracle Cloud Free Tier

Oracle даёт **бесплатный сервер навсегда** (не пробный период — реально бесплатно):

1. Зайди на https://cloud.oracle.com/
2. Нажми **Start for Free** / **Sign Up**
3. Зарегистрируйся (понадобится email и банковская карта — **деньги НЕ спишут**, карта нужна для верификации)
4. После регистрации зайди в **Dashboard** → **Create a VM instance**
5. Настройки:
   - **Image**: Ubuntu 22.04 (нажми Change Image → Ubuntu)
   - **Shape**: VM.Standard.E2.1.Micro (**бесплатный** — так и будет написано "Always Free")
   - **Networking**: оставь как есть
   - **Add SSH keys**: выбери "Generate a key pair for me" → **скачай приватный ключ** (файл .key), он понадобится для подключения
6. Нажми **Create**
7. Подожди ~2 минуты, пока сервер запустится
8. На странице сервера найди **Public IP Address** — это и есть IP твоего VPS (например `129.151.40.55`)

> **Важно!** После создания сервера, нужно открыть порт для VPN:
> - В Oracle Dashboard → Networking → Virtual Cloud Networks → твоя VCN → Security Lists → Default Security List
> - Нажми **Add Ingress Rules**
> - Source CIDR: `0.0.0.0/0`
> - IP Protocol: **UDP**
> - Destination Port Range: `51820`
> - Нажми **Add**

### Платные варианты (если хочешь конкретную страну)

| Провайдер | Цена | Страны |
|-----------|------|--------|
| [Aeza](https://aeza.net) | от ₽150/мес | Нидерланды, Германия и др. Оплата рублями |
| [Hetzner](https://hetzner.cloud) | от €4/мес | Германия, Финляндия, США |
| [Vultr](https://vultr.com) | от $3.50/мес | 30+ стран |

При покупке выбирай:
- **OS: Ubuntu 22.04**
- Самый дешёвый тариф (512 MB RAM хватит)

**Результат этого шага:** у тебя есть IP-адрес сервера (например `129.151.40.55`) и способ подключиться к нему (пароль или SSH-ключ).

---

## Шаг 2. Установи нужные программы на свой ПК

### 2.1. Установи Python

Python — это язык программирования, на котором написан DevVPN. Нужен для запуска.

**Windows:**
1. Зайди на https://www.python.org/downloads/
2. Скачай последнюю версию (кнопка "Download Python 3.x.x")
3. Запусти установщик
4. **ОБЯЗАТЕЛЬНО** поставь галочку **"Add Python to PATH"** на первом экране!
5. Нажми Install Now

**macOS:**
```bash
brew install python
```
Если нет brew — поставь его: https://brew.sh

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip git
```

### 2.2. Установи Git

Git нужен, чтобы скачать проект.

**Windows:** скачай с https://git-scm.com/download/win и установи (всё по умолчанию)

**macOS / Linux:** уже установлен (или `sudo apt install git`)

### 2.3. Установи WireGuard на ПК

WireGuard — это программа, которая делает само VPN-подключение.

**Windows:** скачай с https://www.wireguard.com/install/ и установи

**macOS:** скачай из App Store: https://apps.apple.com/us/app/wireguard/id1451685025

**Linux:**
```bash
sudo apt install wireguard
```

**Результат этого шага:** на ПК установлены Python, Git и WireGuard.

---

## Шаг 3. Скачай DevVPN и подготовь его

Открой **терминал** (на Windows это "Командная строка" или "PowerShell" — найди в меню Пуск).

```bash
git clone https://github.com/gensinhuj2-arch/devVpn.git
cd devVpn
pip install -r requirements.txt
```

> Если `pip` не работает, попробуй `pip3 install -r requirements.txt`

**Что это делает:**
- `git clone ...` — скачивает проект DevVPN на твой компьютер
- `cd devVpn` — заходит в папку проекта
- `pip install ...` — ставит нужные библиотеки Python

**Результат:** папка `devVpn` появилась на твоём ПК со всеми файлами проекта.

---

## Шаг 4. Укажи IP своего сервера

Открой файл `servers.json` в любом текстовом редакторе (Блокнот, VS Code, или любой другой).

Найди строчку:
```
"endpoint": "nl.your-server.com:51820"
```

Замени `nl.your-server.com` на **IP-адрес твоего VPS**. Например:
```
"endpoint": "129.151.40.55:51820"
```

Если у тебя **только один сервер**, удали все остальные серверы из списка и оставь только один. Файл должен выглядеть так:

```json
{
  "servers": [
    {
      "name": "My VPN Server",
      "code": "NL",
      "flag": "🇳🇱",
      "endpoint": "129.151.40.55:51820",
      "port": 51820,
      "dns": "1.1.1.1, 1.0.0.1",
      "allowed_ips": "0.0.0.0/0, ::/0",
      "server_public_key": ""
    }
  ]
}
```

> `"name"` — можешь написать что угодно, это просто название для тебя.
> `"server_public_key": ""` — оставь пустым, программа сама заполнит.

**Результат:** файл `servers.json` содержит IP твоего VPS.

---

## Шаг 5. Сгенерируй ключи и конфиги

В терминале (ты должен быть в папке `devVpn`):

```bash
python tools/generate_configs.py
```

> Если не работает, попробуй `python3 tools/generate_configs.py`

**Что произойдёт:**
- В папке `configs/` появятся файлы вроде `nl.conf` — это конфиг для подключения с ПК
- В папке `qrcodes/` появятся картинки с QR-кодами — для подключения с телефона
- В папке `server_deploy/` появятся файлы вроде `wg0-nl.conf` — это конфиг для сервера

**Если нужно несколько подключений** (например ПК + телефон):
```bash
python tools/generate_configs.py --clients 2
```
Это создаст отдельные конфиги для каждого устройства.

**Результат:** появились папки `configs/`, `qrcodes/`, `server_deploy/` с файлами.

---

## Шаг 6. Настрой сервер (VPS)

Это самый важный шаг — нужно установить WireGuard на сервер и загрузить туда конфиг.

### 6.1. Подключись к серверу

**Если у тебя пароль от VPS (обычно у платных провайдеров):**

Windows (PowerShell):
```bash
ssh root@129.151.40.55
```
Введи пароль, когда попросит. Пароль не отображается при вводе — это нормально.

**Если у тебя SSH-ключ (Oracle Cloud):**

Windows (PowerShell):
```bash
ssh -i C:\Users\ТВОЁИМЯ\Downloads\ssh-key.key ubuntu@129.151.40.55
```
Замени путь к ключу и IP на свои. Имя пользователя `ubuntu` (не `root`!) для Oracle.

Linux/macOS:
```bash
ssh -i ~/Downloads/ssh-key.key ubuntu@129.151.40.55
```

> Если спросит "Are you sure you want to continue connecting?" — напиши `yes` и нажми Enter.

### 6.2. Установи WireGuard на сервере

После подключения ты «внутри» сервера. Выполни эти команды **одну за другой**:

```bash
sudo apt update
sudo apt install -y wireguard
```

### 6.3. Включи пересылку трафика

```bash
echo "net.ipv4.ip_forward = 1" | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

Должно вывести `net.ipv4.ip_forward = 1` — это значит, что сервер теперь умеет пересылать трафик (необходимо для VPN).

### 6.4. Отключись от сервера

```bash
exit
```

Ты вернёшься на свой ПК.

### 6.5. Загрузи серверный конфиг на VPS

Теперь нужно отправить сгенерированный конфиг с твоего ПК на сервер.

**Если логинишься по паролю:**
```bash
scp server_deploy/wg0-nl.conf root@129.151.40.55:/etc/wireguard/wg0.conf
```

**Если логинишься по SSH-ключу (Oracle):**
```bash
scp -i ~/Downloads/ssh-key.key server_deploy/wg0-nl.conf ubuntu@129.151.40.55:~/wg0.conf
```
Потом подключись к серверу ещё раз и перенеси файл:
```bash
ssh -i ~/Downloads/ssh-key.key ubuntu@129.151.40.55
sudo mv ~/wg0.conf /etc/wireguard/wg0.conf
```

> **Важно!** Проверь имя сетевого интерфейса сервера:
> ```bash
> ip route | grep default
> ```
> Увидишь что-то вроде `default via 10.0.0.1 dev ens3`. Запомни то, что после `dev` (здесь — `ens3`).
>
> Теперь проверь конфиг:
> ```bash
> sudo cat /etc/wireguard/wg0.conf
> ```
> Если в конфиге написано `eth0`, а у тебя `ens3` — замени:
> ```bash
> sudo sed -i 's/eth0/ens3/g' /etc/wireguard/wg0.conf
> ```

### 6.6. Запусти WireGuard на сервере

```bash
sudo systemctl enable --now wg-quick@wg0
```

Это запустит VPN-сервер и сделает так, чтобы он запускался автоматически при перезагрузке.

### 6.7. Проверь, что работает

```bash
sudo wg show
```

Должно показать что-то вроде:
```
interface: wg0
  public key: abc123...
  private key: (hidden)
  listening port: 51820
```

Если видишь это — **сервер готов!**

Отключись от сервера:
```bash
exit
```

**Результат:** WireGuard работает на сервере и ждёт подключений.

---

## Шаг 7. Подключись к VPN с ПК

У тебя есть **три способа** подключиться. Выбери любой:

### Способ A: Через Web UI (самый простой — рекомендую)

В терминале на своём ПК (в папке `devVpn`):
```bash
python client/web_app.py
```

Откроется ссылка http://localhost:5000 — открой её в браузере.

Ты увидишь список серверов. Нажми на свой сервер → нажми **Connect**.

Если IP вверху страницы изменился на IP твоего VPS — **VPN работает!**

> На Linux/macOS нужно запускать с `sudo`:
> ```bash
> sudo python client/web_app.py
> ```

### Способ B: Через WireGuard напрямую (без нашего интерфейса)

**Windows:**
1. Открой программу WireGuard (ту, что установил в шаге 2.3)
2. Нажми **Add Tunnel** → **Import tunnel(s) from file...**
3. Выбери файл `configs/nl.conf` (в папке `devVpn/configs/`)
4. Нажми **Activate**
5. Когда статус станет "Active" — VPN работает!

**Linux / macOS:**
```bash
sudo wg-quick up configs/nl.conf
```

Для отключения:
```bash
sudo wg-quick down configs/nl.conf
```

### Проверь, что VPN работает

Зайди на https://whatismyip.com — должен показать IP твоего VPS, а не твой домашний IP.

Или в терминале:
```bash
curl https://api.ipify.org
```

---

## Шаг 8. Подключи Android (необязательно)

1. Установи приложение **WireGuard** из Google Play: https://play.google.com/store/apps/details?id=com.wireguard.android
2. Открой приложение
3. Нажми **+** (плюс) → **Scan from QR code**
4. Покажи телефону QR-код из файла `qrcodes/nl.png` (открой его на ПК)
   - Или зайди в Web UI и нажми кнопку **QR** рядом с сервером
5. Нажми тумблер — VPN подключится
6. Проверь: открой https://whatismyip.com на телефоне — должен показать IP VPS

---

## Готово!

Теперь у тебя свой VPN! Краткое напоминание:

| Действие | Команда |
|----------|---------|
| Запустить Web UI | `python client/web_app.py` → http://localhost:5000 |
| Подключиться без GUI (Linux) | `sudo wg-quick up configs/nl.conf` |
| Отключиться без GUI (Linux) | `sudo wg-quick down configs/nl.conf` |
| Проверить IP | https://whatismyip.com или `curl https://api.ipify.org` |
| Сгенерировать ещё конфиги | `python tools/generate_configs.py --clients 3` |

---

## Если что-то не работает

| Проблема | Что делать |
|----------|-----------|
| `python` не найден | Попробуй `python3` вместо `python`. На Windows — переустанови Python с галочкой "Add to PATH" |
| `pip` не найден | Попробуй `pip3`. На Windows — переустанови Python с галочкой "Add to PATH" |
| `wg-quick: command not found` | Установи WireGuard (шаг 2.3) |
| `Permission denied` или `Operation not permitted` | Запускай с `sudo` (Linux/macOS). На Windows — запусти терминал от администратора |
| VPN подключился, но IP не поменялся | На сервере проверь: `cat /proc/sys/net/ipv4/ip_forward` — должно быть `1`. Если `0`, повтори шаг 6.3 |
| Подключение зависает / нет handshake | Проверь, что порт 51820/UDP открыт на сервере (шаг 1, Oracle: ingress rule) |
| `eth0` не найден на сервере | Замени `eth0` в конфиге на правильное имя интерфейса (см. шаг 6.5) |
| QR-код не сканируется | Увеличь картинку на экране, поднеси телефон ближе |
| `ssh: connect to host ... port 22: Connection timed out` | Проверь IP сервера. Сервер запущен? |

---

## Структура проекта

```
devVpn/
├── client/                # Клиенты
│   ├── app.py             # Desktop GUI (окно на ПК)
│   ├── web_app.py         # Web UI (в браузере)
│   └── wg_manager.py      # Управление WireGuard
├── tools/
│   └── generate_configs.py # Генератор конфигов и ключей
├── server/
│   ├── install.sh          # Установка WireGuard на сервер
│   └── add_client.sh       # Добавление клиента на сервер
├── servers.json            # Список серверов (тут указываешь IP)
├── configs/                # Конфиги для подключения с ПК (создаются в шаге 5)
├── qrcodes/                # QR-коды для Android (создаются в шаге 5)
└── server_deploy/          # Конфиги для сервера (создаются в шаге 5)
```
