import re
import socket

_HOST_LABEL_PATTERN = re.compile(
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
)


class DNSResolutionError(Exception):
    pass


def validate_hostname(hostname: str) -> str:
    normalized_hostname = hostname.strip().lower()
    if normalized_hostname.endswith("."):
        normalized_hostname = normalized_hostname[:-1]
    if not normalized_hostname or len(normalized_hostname) > 253:
        raise ValueError("Hostname must contain between 1 and 253 characters.")

    labels = normalized_hostname.split(".")
    if any(
        len(label) > 63 or _HOST_LABEL_PATTERN.fullmatch(label) is None
        for label in labels
    ):
        raise ValueError("Hostname must contain valid DNS name labels.")

    return normalized_hostname


def resolve_hostname(hostname: str) -> list[str]:
    normalized_hostname = validate_hostname(hostname)
    try:
        results = socket.getaddrinfo(
            normalized_hostname,
            None,
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror as exc:
        raise DNSResolutionError(
            f"Could not resolve hostname '{normalized_hostname}'."
        ) from exc

    addresses = list(dict.fromkeys(result[4][0] for result in results))
    if not addresses:
        raise DNSResolutionError(
            f"No addresses were found for hostname '{normalized_hostname}'."
        )

    return addresses
