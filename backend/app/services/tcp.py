import socket
import time
from dataclasses import dataclass

from app.services.dns import validate_hostname

TCP_CONNECT_TIMEOUT_SECONDS = 2.0


@dataclass(frozen=True)
class TCPCheckResult:
    hostname: str
    port: int
    reachable: bool
    latency_ms: float
    error: str | None


def check_tcp_connectivity(hostname: str, port: int) -> TCPCheckResult:
    normalized_hostname = validate_hostname(hostname)
    if not 1 <= port <= 65535:
        raise ValueError("Port must be between 1 and 65535.")

    start_time = time.monotonic()
    error: str | None = None
    try:
        with socket.create_connection(
            (normalized_hostname, port),
            timeout=TCP_CONNECT_TIMEOUT_SECONDS,
        ):
            pass
    except socket.gaierror:
        error = "Hostname could not be resolved."
    except TimeoutError:
        error = "Connection timed out."
    except ConnectionRefusedError:
        error = "Connection refused."
    except OSError as exc:
        error = f"Network error: {exc.strerror or exc}"

    return TCPCheckResult(
        hostname=normalized_hostname,
        port=port,
        reachable=error is None,
        latency_ms=(time.monotonic() - start_time) * 1000,
        error=error,
    )
