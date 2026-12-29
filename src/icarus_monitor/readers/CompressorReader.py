from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence
import requests


@dataclass(frozen=True)
class RegisterSpec:
    code: str
    scale: float = 1.0
    signed: bool = False
    byte_order: str = "big"  # "big" or "little"
    word_slice: tuple[int, int] = (0, 8)  # (start_hex_char, end_hex_char)


class CompressorProtocolError(RuntimeError):
    """Raised when the mkv.cgi response cannot be decoded."""


class CompressorReader:
    """Client for querying a Leybold Coolpak 2000i mkv.cgi web interface."""

    REGISTER_MAP: Dict[str, Optional[RegisterSpec]] = {
        # Analog Inputs (0x3002): Int16(1) -> chars [0:4]
        "low_pressure_dpc": RegisterSpec(code="300201", scale=0.01, signed=True, word_slice=(0, 4)),
        "high_pressure_dpc": RegisterSpec(code="300202", scale=0.01, signed=True, word_slice=(0, 4)),
        "helium_scroll_temperature": RegisterSpec(code="300203", scale=0.1, signed=True, word_slice=(0, 4)),
        "helium_heat_exchange_temperature": RegisterSpec(code="300204", scale=0.1, signed=True, word_slice=(0, 4)),
        "controller_temperature": RegisterSpec(code="300208", scale=0.1, signed=True, word_slice=(0, 4)),
        # Machine State (0x3001): Int16(0) -> chars [4:8]
        "machine_status": RegisterSpec(code="300108", scale=1.0, signed=True, word_slice=(4, 8)),
        # Digital Inputs (0x3003): UInt16(1) -> chars [0:4]
        "operation_point_1": RegisterSpec(code="300304", scale=1.0, signed=False, word_slice=(0, 4)),
        "operation_point_2": RegisterSpec(code="300305", scale=1.0, signed=False, word_slice=(0, 4)),
        "operation_point_3": RegisterSpec(code="300306", scale=1.0, signed=False, word_slice=(0, 4)),
        "motor_running": RegisterSpec(code="300308", scale=1.0, signed=False, word_slice=(0, 4)),
        # Digital Outputs (0x3005): UInt16(1) -> chars [0:4]
        "run_enable_main_motor": RegisterSpec(code="300503", scale=1.0, signed=False, word_slice=(0, 4)),
        "fan_motor": RegisterSpec(code="300504", scale=1.0, signed=False, word_slice=(0, 4)),
        # Special Protections (0x310E): UInt16(0) status -> chars [4:8]
        "boost_mode_alarm": RegisterSpec(code="310e3a", scale=1.0, signed=False, word_slice=(4, 8)),
        # Counters (0x3007): UInt32() -> chars [0:8]
        "running_hours": RegisterSpec(code="300701", scale=1.0 / 3600.0, signed=False, word_slice=(0, 8)),
        "motor_starts": RegisterSpec(code="300703", scale=1.0, signed=False, word_slice=(0, 8)),
    }

    def __init__(
        self,
        host: str = "192.168.100.100",
        port: int = 80,
        timeout: float = 5.0,
        register_map: Optional[Dict[str, Optional[RegisterSpec]]] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.base_url = f"http://{host}:{port}/cgi-bin/mkv.cgi"
        self.timeout = timeout
        self.registers: Dict[str, Optional[RegisterSpec]] = (
            dict(register_map) if register_map is not None else dict(self.REGISTER_MAP)
        )
        self._session = session or requests.Session()
        self._session.headers.update(
            {
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": f"http://{host}:{port}/",
            }
        )

    def close(self) -> None:
        """Close the underlying HTTP session if it is still open."""
        session = getattr(self, "_session", None)
        self._session = None
        if session is not None:
            try:
                session.close()
            except Exception:
                pass

    def __enter__(self) -> "CompressorReader":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    @staticmethod
    def _split_question_codes(question: str) -> List[str]:
        cleaned = question.strip()
        if len(cleaned) % 6 != 0:
            raise ValueError(f"QUESTION length must be a multiple of 6, got {len(cleaned)}")
        return [cleaned[i : i + 6] for i in range(0, len(cleaned), 6)]

    @staticmethod
    def _split_response_slots(body: str) -> List[str]:
        cleaned = "".join(body.split())
        if len(cleaned) % 8 != 0:
            raise CompressorProtocolError(
                f"Expected response length multiple of 8 hex chars, got {len(cleaned)}"
            )
        return [cleaned[i : i + 8] for i in range(0, len(cleaned), 8)]

    @staticmethod
    def _decode_slot(slot: str, spec: RegisterSpec) -> float:
        cleaned = "".join(slot.split()).upper()
        if "X" in cleaned or len(cleaned) != 8:
            raise CompressorProtocolError(f"Masked/invalid slot '{slot}' for code {spec.code}")
        start, end = spec.word_slice
        raw = bytes.fromhex(cleaned[start:end])
        value = int.from_bytes(raw, byteorder=spec.byte_order, signed=spec.signed)
        return float(value) * spec.scale

    def query_raw(self, question_codes: Sequence[str]) -> Dict[str, str]:
        if self._session is None:
            raise RuntimeError("CompressorReader session is closed.")

        """Send a QUESTION batch and return {6_hex_code: 8_hex_slot}."""
        if not question_codes:
            return {}
        payload = {"QUESTION": "".join(code.upper() for code in question_codes)}
        resp = self._session.post(self.base_url, data=payload, timeout=self.timeout)
        resp.raise_for_status()

        slots = self._split_response_slots(resp.text)
        if len(slots) != len(question_codes):
            raise CompressorProtocolError(
                f"Slot count mismatch: sent {len(question_codes)} codes, got {len(slots)} slots"
            )
        return dict(zip((c.upper() for c in question_codes), slots))

    def query_many(self, keys: Iterable[str]) -> Dict[str, float]:
        """Query multiple named parameters in one request and return floats."""
        key_list = list(keys)
        specs: List[RegisterSpec] = []
        for key in key_list:
            spec = self.registers.get(key)
            if spec is None:
                raise KeyError(f"No RegisterSpec configured for '{key}'")
            specs.append(spec)

        raw_map = self.query_raw([s.code for s in specs])
        return {
            key: self._decode_slot(raw_map[spec.code.upper()], spec)
            for key, spec in zip(key_list, specs)
        }

    def _read_float(self, key: str) -> float:
        return self.query_many([key])[key]

    def read_all(self, prefix: str = "") -> Dict[str, float]:
        """Query all configured registers in one batch and return {name: value}."""
        configured = [(key, spec) for key, spec in self.registers.items() if spec is not None]
        if not configured:
            return {}

        clean_prefix = prefix.strip("_")
        keys = [key for key, _ in configured]
        specs = [spec for _, spec in configured]
        out_keys = [
            f"{clean_prefix}_{key.lstrip('_')}" if clean_prefix else key.lstrip("_")
            for key in keys
        ]

        try:
            raw_map = self.query_raw([spec.code for spec in specs])
        except Exception:
            return {out_key: float("nan") for out_key in out_keys}

        results: Dict[str, float] = {}
        for out_key, key, spec in zip(out_keys, keys, specs):
            slot = raw_map.get(spec.code.upper())
            if slot is None:
                results[out_key] = float("nan")
                continue
            try:
                results[out_key] = self._decode_slot(slot, spec)
            except Exception:
                results[out_key] = float("nan")
        return results

    # Requested parameter readers (all return float)
    def get_low_pressure_dpc(self) -> float:
        return self._read_float("low_pressure_dpc")

    def get_high_pressure_dpc(self) -> float:
        return self._read_float("high_pressure_dpc")

    def get_helium_scroll_temperature(self) -> float:
        return self._read_float("helium_scroll_temperature")

    def get_helium_heat_exchange_temperature(self) -> float:
        return self._read_float("helium_heat_exchange_temperature")

    def get_controller_temperature(self) -> float:
        return self._read_float("controller_temperature")

    def get_machine_status(self) -> float:
        return self._read_float("machine_status")

    def get_operation_point_1(self) -> float:
        return self._read_float("operation_point_1")

    def get_operation_point_2(self) -> float:
        return self._read_float("operation_point_2")

    def get_operation_point_3(self) -> float:
        return self._read_float("operation_point_3")

    def get_motor_running(self) -> float:
        return self._read_float("motor_running")

    def get_run_enable_main_motor(self) -> float:
        return self._read_float("run_enable_main_motor")

    def get_fan_motor(self) -> float:
        return self._read_float("fan_motor")

    def get_boost_mode_alarm(self) -> float:
        return self._read_float("boost_mode_alarm")

    def get_running_hours(self) -> float:
        return self._read_float("running_hours")

    def get_motor_starts(self) -> float:
        return self._read_float("motor_starts")