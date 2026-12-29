import csv
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
import requests

class Monitor:
    """Minimal, single-cadence lab telemetry logger (Wide CSV + VictoriaMetrics)."""

    def __init__(
        self,
        measurement: str = "lab_telemetry",
        period: float = 1.0,
        csv_path: Optional[str] = "AUTO",
        vm_url: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
    ):
        self.measurement = measurement
        self.period = period
        self.vm_url = vm_url
        self.tags = tags or {}

        if csv_path == "AUTO":
            stamp = time.strftime("%Y%m%d_%H%M%S")
            self.csv_path: Optional[Path] = Path(f"logs/{measurement}_{stamp}.csv")
        else:
            self.csv_path = Path(csv_path) if csv_path else None

        self._sensors: List[Dict[str, Any]] = []
        self._csv_columns: Optional[List[str]] = None

    def watch(self, func: Callable[[], Any], name: Optional[str] = None):
        """Register a function or method to poll every `self.period` seconds."""
        sensor_name = name or getattr(func, "__name__", "sensor")
        self._sensors.append({"func": func, "name": sensor_name, "channels": [sensor_name]})

    def start(self):
        """Run the logging loop until Ctrl+C."""
        if not self._sensors:
            raise RuntimeError("No sensors registered. Call monitor.watch() first.")

        print(f"[labmon] Logging {len(self._sensors)} sensor(s) every {self.period}s. Press Ctrl+C to stop.")
        next_run = time.monotonic()

        try:
            while True:
                now_ns = time.time_ns()
                row: Dict[str, Any] = {}

                for s in self._sensors:
                    try:
                        res = s["func"]()
                        if isinstance(res, dict):
                            s["channels"] = list(res.keys())
                            row.update(res)
                        else:
                            row[s["name"]] = res
                    except Exception as e:
                        print(f"[labmon] Warning: '{s['name']}' failed ({e}) -> NaN")
                        row.update({ch: float("nan") for ch in s["channels"]})

                if self.csv_path:
                    self._write_csv(now_ns, row)
                if self.vm_url:
                    self._write_vm(now_ns, row)

                next_run += self.period
                time.sleep(max(0.0, next_run - time.monotonic()))

        except KeyboardInterrupt:
            print("\n[labmon] Stopped cleanly.")

    def _write_csv(self, ts_ns: int, row: Dict[str, Any]):
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        file_exists = self.csv_path.exists()
        if self._csv_columns is None:
            self._csv_columns = ["timestamp_utc", "iso_time"] + list(row.keys())

        ts_sec = ts_ns / 1e9
        iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts_sec))
        values = [row.get(col, float("nan")) for col in self._csv_columns[2:]]

        with open(self.csv_path, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(self._csv_columns)
            writer.writerow([f"{ts_sec:.3f}", iso] + values)

    def _write_vm(self, ts_ns: int, row: Dict[str, Any]):
        tag_str = "".join(f",{k}={v}" for k, v in self.tags.items())
        fields = [f"{k}={repr(v)}" for k, v in row.items() if isinstance(v, (int, float)) and v == v]
        if not fields:
            return
        try:
            requests.post(self.vm_url, data=f"{self.measurement}{tag_str} {','.join(fields)} {ts_ns}", timeout=1.0)
        except Exception as e:
            print(f"[labmon] VictoriaMetrics write failed: {e}")
