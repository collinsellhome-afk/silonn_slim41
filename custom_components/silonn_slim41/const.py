"""Constants for the Silonn SLIM41 Ice Maker integration."""

from __future__ import annotations

DOMAIN = "silonn_slim41"
DEFAULT_NAME = "Silonn SLIM41"
DEFAULT_PROTOCOL_VERSION = "3.5"
DEFAULT_SCAN_INTERVAL = 15

CONF_DEVICE_ID = "device_id"
CONF_LOCAL_KEY = "local_key"
CONF_PROTOCOL_VERSION = "protocol_version"
CONF_HOST = "host"
CONF_NAME = "name"

SUPPORTED_PROTOCOL_VERSIONS = ["3.5", "3.4", "3.3", "3.2", "3.1"]

# Verified Tuya DPS IDs for Silonn SLIM41 (SmartBQ / Tuya Protocol 3.5)
# All DPs carry JSON-encoded strings inside Tuya DPS payloads.
DP_POWER = 101           # R/W: {"type": 0|1} - Sleep/Standby (0) vs Powered On (1)
DP_MAKE_ICE = 102        # R/W: {"type": 0|1} - Start/Stop ice making
DP_SELF_CLEAN = 103      # R/W: {"type": 0|1} - Start/Cancel self-cleaning
DP_STATUS_104 = 104      # RO:  {"type": 0|1} - Auxiliary status flag
DP_CYCLE_STATE = 105     # RO:  {"type": int, "reason": int, "time": int}
DP_STATUS_106 = 106      # RO:  {"type": 0|1} - Auxiliary status flag
DP_STATUS_107 = 107      # RO:  {"type": 0|1} - Auxiliary status flag (seen as 1 in idle snapshot)
DP_STATUS_108 = 108      # RO:  {"type": 0|1} - Auxiliary status flag
DP_ICE_ACTIVE = 109      # RO:  {"type": 0|1} - Active ice-making indicator
DP_CLEAN_STATE = 110     # RO:  {"type": 0|1, "time": int} - Clean active + remaining seconds
DP_ERROR_STATE = 113     # RO:  {"error": 000000, "init": 1} - Note: unquoted leading zeros
DP_DEVICE_INFO = 114     # RO:  Metadata & device settings (id, sn, clean_time, key_stone, etc.)
