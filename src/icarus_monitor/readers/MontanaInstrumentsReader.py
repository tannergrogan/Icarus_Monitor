import socket
from typing import Callable, Dict, Tuple


def _recv_exact(sock: socket.socket, nbytes: int) -> bytes:
    """Read exactly nbytes from a TCP socket or raise ConnectionError."""
    chunks = []
    remaining = nbytes
    while remaining > 0:
        chunk = sock.recv(remaining)
        if not chunk:
            raise ConnectionError("Connection closed before full message was received.")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


class MontanaInstrumentsReader:
    def __init__(self, hostIP: str = "127.0.0.1", port: int = 7773, timeout: float = 5.0):
        self.sock: socket.socket | None = socket.create_connection(
            (hostIP, port), timeout=timeout
        )

    def close(self) -> None:
        """Close the TCP socket if it is still open."""
        sock = self.sock
        self.sock = None
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass

    def __enter__(self) -> "MontanaInstrumentsReader":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def query(self, command: bytes) -> str:
        if self.sock is None:
            raise ConnectionError("MontanaInstrumentsReader socket is closed.")

        framed_command = f"{len(command):02d}".encode("ascii") + command
        self.sock.sendall(framed_command)

        length_header = _recv_exact(self.sock, 2)
        payload_length = int(length_header.decode("ascii"))
        payload = _recv_exact(self.sock, payload_length).decode("ascii").strip()
        return payload

    def read_Stage1Temp(self) -> float:
        payload = self.query(b"GS1T")
        temperature = float(payload)
        return float("nan") if temperature == -0.1 else temperature

    def read_Stage2Temp(self) -> float:
        payload = self.query(b"GS2T")
        temperature = float(payload)
        return float("nan") if temperature == -0.1 else temperature

    def read_PlatformTemp(self) -> float:
        payload = self.query(b"GPT")
        temperature = float(payload)
        return float("nan") if temperature == -0.1 else temperature

    def read_PlatformHeat(self) -> float:
        payload = self.query(b"GPHP")
        temperature = float(payload)
        return float("nan") if temperature == -0.1 else temperature

    def read_Stage1Heat(self) -> float:
        payload = self.query(b"GS1HP")
        temperature = float(payload)
        return float("nan") if temperature == -0.1 else temperature

    def read_Stage2Heat(self) -> float:
        payload = self.query(b"GS2HP")
        temperature = float(payload)
        return float("nan") if temperature == -0.1 else temperature

    def read_all(self, prefix: str = "") -> Dict[str, float]:
        """Query all Montana channels over the open socket with per-channel fault isolation."""
        channels: Tuple[Tuple[str, Callable[[], float]], ...] = (
            ("stage1_temp", self.read_Stage1Temp),
            ("stage2_temp", self.read_Stage2Temp),
            ("platform_temp", self.read_PlatformTemp),
            ("platform_heat", self.read_PlatformHeat),
            ("stage1_heat", self.read_Stage1Heat),
            ("stage2_heat", self.read_Stage2Heat),
        )

        clean_prefix = prefix.strip("_")
        results: Dict[str, float] = {}
        for key, reader_fn in channels:
            clean_key = key.lstrip("_")
            out_key = f"{clean_prefix}_{clean_key}" if clean_prefix else clean_key
            try:
                results[out_key] = reader_fn()
            except Exception:
                results[out_key] = float("nan")
        return results