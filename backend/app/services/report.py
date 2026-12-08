from dataclasses import dataclass

from app.services.dns import resolve_hostname, validate_hostname
from app.services.tcp import TCPCheckResult, check_tcp_connectivity


@dataclass(frozen=True)
class DiagnosticReport:
    hostname: str
    resolved_addresses: list[str]
    tcp_result: TCPCheckResult


def create_diagnostic_report(hostname: str, port: int) -> DiagnosticReport:
    normalized_hostname = validate_hostname(hostname)
    if not 1 <= port <= 65535:
        raise ValueError("Port must be between 1 and 65535.")

    addresses = resolve_hostname(normalized_hostname)
    tcp_result = check_tcp_connectivity(normalized_hostname, port)
    return DiagnosticReport(
        hostname=normalized_hostname,
        resolved_addresses=addresses,
        tcp_result=tcp_result,
    )
