# Silonn SLIM41 Ice Maker (Home Assistant / HACS)

Local-only Home Assistant integration for the **Silonn SLIM41** smart nugget ice maker (SmartBQ / Tuya Protocol `3.5`).

The SLIM41 encodes its Tuya data points (`101`–`114`) as nested JSON strings (including non-standard leading-zero error codes in DP `113`). This integration communicates directly over your LAN using `tinytuya`—no cloud polling required after initial pairing.

## Installation

### Option A: Manual install (fastest)
1. Copy `custom_components/silonn_slim41/` into your Home Assistant `/config/custom_components/` directory.
2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Add Integration → Silonn SLIM41 Ice Maker**.

### Option B: HACS custom repository
1. Push this folder to a GitHub repository.
2. In HACS / Marketplace, click `⋮` → **Custom repositories**, add your GitHub URL with category **Integration**.
3. Install **Silonn SLIM41 Ice Maker**, restart Home Assistant, and add the integration from **Settings → Devices & services**.

## Configuration
Enter your:
- **IP Address** (recommend setting a DHCP reservation on your router)
- **Device ID** (22-character Tuya ID)
- **Local Key** (changes if you re-pair the device in Smart Life / SmartBQ)
- **Protocol Version** (`3.5` for SLIM41)

## Entities & Verified DP Map

| DP | Payload | Entity | Notes |
|---|---|---|---|
| `101` | `{"type":0\|1}` | **Power** (`switch`) | Standby/Sleep (`0`) vs Powered On (`1`) |
| `102` | `{"type":0\|1}` | **Make Ice** (`switch`) | Automatically powers on (`101`) first if off |
| `103` | `{"type":0\|1}` | **Self-Clean** (`switch`) | Automatically powers on (`101`) first if off |
| `104` | `{"type":0\|1}` | **Status Flag 104** (`binary_sensor`, diagnostic) | Auxiliary status flag |
| `105` | `{"type":int,"reason":int,"time":int}` | **Cycle Type / Reason / Timer** (`sensor`, diagnostic) | Cycle state telemetry |
| `106` | `{"type":0\|1}` | **Status Flag 106** (`binary_sensor`, diagnostic) | Auxiliary status flag |
| `107` | `{"type":0\|1}` | **Status Flag 107** (`binary_sensor`, diagnostic) | Seen as `1` during idle snapshot (likely Ice Full / Water Low) |
| `108` | `{"type":0\|1}` | **Status Flag 108** (`binary_sensor`, diagnostic) | Auxiliary status flag |
| `109` | `{"type":0\|1}` | **Ice Making Active** (`binary_sensor`) | Mirrors active ice-making state |
| `110` | `{"type":0\|1,"time":int}` | **Self-Cleaning Active** (`binary_sensor`) & **Clean Time Remaining** (`sensor`, s) | Verified `900`s (15 min) countdown |
| `113` | `{"error":000000,"init":1}` | **Error** (`binary_sensor`) & **Error Code** (`sensor`) | Sanitizes leading-zero JSON |
| `114` | JSON metadata | Device serial number & attributes on **Error Code** | Includes `clean_time`, `Anti_freeze_check`, `key_stone` |

## Confirming Remaining Status Flags (`104`, `106`, `107`, `108`)
The next time **Water Low**, **Ice Basket Full**, or **Clean Reminder** triggers, check which `Status Flag` binary sensor turns **On** in Home Assistant—you can rename it directly in the UI or open a PR to label it permanently in `binary_sensor.py`.
