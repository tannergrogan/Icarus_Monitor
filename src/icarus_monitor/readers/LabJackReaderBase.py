from typing import Callable, Dict, Tuple
from labyak import LabJack
from ..labyakExtended import close_labjack


class LabJackReaderBase:
    CHANNELS: Tuple[Tuple[str, str], ...] = ()  # (key, method_name)

    def __init__(self, labjack_id) -> None:
        self.labjack = LabJack(devid=labjack_id)

    def close(self) -> None:
        close_labjack(self.labjack)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def read_all(self, prefix: str = "") -> Dict[str, float]:
        out: Dict[str, float] = {}
        clean_prefix = prefix.strip("_")
        for key, method_name in self.CHANNELS:
            clean_key = key.lstrip("_")
            out_key = f"{clean_prefix}_{clean_key}" if clean_prefix else clean_key
            fn: Callable[[], float] = getattr(self, method_name)
            try:
                out[out_key] = float(fn())
            except Exception:
                out[out_key] = float("nan")
        return out