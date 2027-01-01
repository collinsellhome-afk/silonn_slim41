"""Local Tuya Protocol 3.5 API client for the Silonn SLIM41 Ice Maker."""

from __future__ import annotations

import json
import logging
import re
import threading
from typing import Any

import tinytuya

from .const import (
    DP_CLEAN_STATE,
    DP_CYCLE_STATE,
    DP_DEVICE_INFO,
    DP_ERROR_STATE,
    DP_ICE_ACTIVE,
    DP_MAKE_ICE,
    DP_POWER,
    DP_SELF_CLEAN,
    DP_STATUS_104,
    DP_STATUS_106,
    DP_STATUS_107,
    DP_STATUS_108,
)

_LOGGER = logging.getLogger(__name__)

# The SLIM41 firmware emits unquoted leading-zero integers like {"error":000000,"init":1}
# which are invalid in strict JSON. Quote 6-digit error codes or strip leading zeros safely.
_LEADING_ZERO_ERROR_RE = re.compile(r'("error"\s*:\s*)(0\d+)')
_LEADING_ZERO_GENERIC_RE = re.compile(r'(:\s*)0+(\d+)')


def parse_dp_json(raw: Any) -> dict[str, Any]:
    """Parse a JSON-encoded string DP value returned by the SLIM41 firmware."""
    if isinstance(raw, dict):
        return raw
    if raw is None or not isinstance(raw, str):
        return {}

    text = raw.strip()
    if not text:
        return {}

    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        # Preserve leading-zero error strings like "000000" so we keep full code digits.
        sanitized = _LEADING_ZERO_ERROR_RE.sub(r'\1"\2"', text)
        sanitized = _LEADING_ZERO_GENERIC_RE.sub(r"\1\2", sanitized)
        try:
            parsed = json.loads(sanitized)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            _LOGGER.debug("Failed to parse SLIM41 DP JSON payload: %r", raw)
            return {}


class SilonnSlim41Error(Exception):
    """Raised when communication with the ice maker fails."""


class SilonnSlim41Client:
    """Thread-safe local Tuya client for the Silonn SLIM41."""

    def __init__(
        self,
        device_id: str,
        host: str,
        local_key: str,
        protocol_version: str = "3.5",
    ) -> None:
        self._device_id = device_id
        self._host = host
        self._local_key = local_key
        self._protocol_version = float(protocol_version)
        self._lock = threading.Lock()

        self._device = tinytuya.OutletDevice(
            dev_id=self._device_id,
            address=self._host,
            local_key=self._local_key,
            version=self._protocol_version,
        )
        self._device.set_socketTimeout(5)
        self._device.set_socketRetryLimit(2)
        self._device.set_socketPersistent(False)

    def fetch_state(self) -> dict[str, Any]:
        """Query the ice maker over local TCP and return normalized state."""
        with self._lock:
            raw_status = self._device.status()

        if not isinstance(raw_status, dict) or "dps" not in raw_status:
            error_msg = (
                raw_status.get("Error") or raw_status.get("Err") or str(raw_status)
                if isinstance(raw_status, dict)
                else f"Unexpected response: {raw_status!r}"
            )
            raise SilonnSlim41Error(f"Failed to read device status: {error_msg}")

        dps: dict[str, Any] = raw_status["dps"]
        return self._normalize_dps(dps)

    def set_dp_type(self, dp_id: int, value: int) -> None:
        """Send a compact JSON toggle command like {"type":1} to the given DP."""
        payload = json.dumps({"type": int(bool(value))}, separators=(",", ":"))
        with self._lock:
            result = self._device.set_value(dp_id, payload, nowait=False)

        if isinstance(result, dict) and ("Error" in result or "Err" in result):
            error_msg = result.get("Error") or result.get("Err")
            raise SilonnSlim41Error(
                f"Failed to set DP {dp_id} to {payload}: {error_msg}"
            )

    @staticmethod
    def _normalize_dps(dps: dict[str, Any]) -> dict[str, Any]:
        """Normalize raw SLIM41 stringified JSON DPs into Python values."""
        def _dp_type(dp_id: int) -> bool:
            data = parse_dp_json(dps.get(str(dp_id)))
            return bool(data.get("type", 0))

        cycle = parse_dp_json(dps.get(str(DP_CYCLE_STATE)))
        clean = parse_dp_json(dps.get(str(DP_CLEAN_STATE)))
        err = parse_dp_json(dps.get(str(DP_ERROR_STATE)))
        info = parse_dp_json(dps.get(str(DP_DEVICE_INFO)))

        raw_error_code = err.get("error", "000000")
        error_code = str(raw_error_code).zfill(6)
        has_error = error_code != "000000"

        return {
            "raw_dps": dps,
            "power": _dp_type(DP_POWER),
            "make_ice": _dp_type(DP_MAKE_ICE),
            "self_clean": _dp_type(DP_SELF_CLEAN),
            "status_104": _dp_type(DP_STATUS_104),
            "status_106": _dp_type(DP_STATUS_106),
            "status_107": _dp_type(DP_STATUS_107),
            "status_108": _dp_type(DP_STATUS_108),
            "ice_active": _dp_type(DP_ICE_ACTIVE),
            "clean_active": bool(clean.get("type", 0)),
            "clean_time_remaining": int(clean.get("time", 0) or 0),
            "cycle_type": int(cycle.get("type", 0) or 0),
            "cycle_reason": int(cycle.get("reason", 0) or 0),
            "cycle_time": int(cycle.get("time", 0) or 0),
            "error_code": error_code,
            "has_error": has_error,
            "init": bool(err.get("init", 0)),
            "device_info": info,
        }
