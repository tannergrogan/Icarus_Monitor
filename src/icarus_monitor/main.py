from pathlib import Path
import time

from . import labmon
from .readers.CompressorReader import CompressorReader
from .readers.IcarusCavityReader import IcarusCavityReader
from .readers.IcarusChamberTempReader import IcarusChamberTempReader
from .readers.IcarusCryoReader import IcarusCryoReader
from .readers.IcarusPNCLaserReader import IcarusPNCLaserReader
from .readers.IcarusVacuumReader import IcarusVacuumReader
from .readers.MontanaInstrumentsReader import MontanaInstrumentsReader

VM_URL = "http://localhost:8428/write"
PERIOD_SECONDS = 60.0


def main() -> None:
    stamp = time.strftime("%Y%m%d_%H%M%S")
    log_dir = Path(__file__).resolve().parents[2] / "logs"
    csv_file = log_dir / f"icarus_telemetry_{stamp}.csv"

    readers = [
        ("chamber_temp", IcarusChamberTempReader(), "chamber"),
        ("cryo", IcarusCryoReader(), "cryo"),
        ("vacuum", IcarusVacuumReader(), ""),
        ("pnc_laser", IcarusPNCLaserReader(), ""),
        ("cavity", IcarusCavityReader(), ""),
        ("compressor", CompressorReader(), "compressor"),
    ]
    # readers = [
        # ("chamber_temp", IcarusChamberTempReader(), "chamber"),
        # ("cryo", IcarusCryoReader(), "cryo"),
        # ("vacuum", IcarusVacuumReader(), ""),
        # ("pnc_laser", IcarusPNCLaserReader(), ""),
        # ("cavity", IcarusCavityReader(), ""),
        # ("compressor", CompressorReader(), "compressor"),
        # ("montana", MontanaInstrumentsReader(), "montana"),
    # ]

    monitor = labmon.Monitor(
        measurement="icarus_telemetry",
        period=PERIOD_SECONDS,
        csv_path=str(csv_file),
        vm_url=VM_URL,
    )

    for name, reader, prefix in readers:
        monitor.watch(
            lambda r=reader, p=prefix: r.read_all(prefix=p),
            name=name,
        )

    try:
        monitor.start()
    finally:
        for _, reader, _ in readers:
            close_fn = getattr(reader, "close", None)
            if callable(close_fn):
                close_fn()


if __name__ == "__main__":
    main()