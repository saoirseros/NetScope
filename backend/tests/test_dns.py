import socket
import unittest
from unittest.mock import patch

from app.services.dns import (
    DNSResolutionError,
    resolve_hostname,
    validate_hostname,
)


class ValidateHostnameTests(unittest.TestCase):
    def test_normalizes_hostname(self) -> None:
        self.assertEqual(validate_hostname(" Example.COM. "), "example.com")

    def test_rejects_invalid_dns_labels(self) -> None:
        for hostname in ("not a hostname", "example.com.."):
            with self.subTest(hostname=hostname):
                with self.assertRaises(ValueError):
                    validate_hostname(hostname)


class ResolveHostnameTests(unittest.TestCase):
    def test_returns_unique_addresses(self) -> None:
        with patch("app.services.dns.socket.getaddrinfo") as getaddrinfo:
            getaddrinfo.return_value = [
                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
                (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
                (
                    socket.AF_INET6,
                    socket.SOCK_STREAM,
                    6,
                    "",
                    ("2001:db8::1", 0, 0, 0),
                ),
            ]

            self.assertEqual(
                resolve_hostname("example.com"),
                ["192.0.2.1", "2001:db8::1"],
            )

    def test_reports_resolution_failure(self) -> None:
        with patch(
            "app.services.dns.socket.getaddrinfo",
            side_effect=socket.gaierror,
        ):
            with self.assertRaises(DNSResolutionError):
                resolve_hostname("missing.example")
