import unittest
from unittest.mock import patch

from app.services.dns import DNSResolutionError
from app.services.report import create_diagnostic_report
from app.services.tcp import TCPCheckResult


class DiagnosticReportTests(unittest.TestCase):
    def test_combines_dns_and_tcp_results(self) -> None:
        tcp_result = TCPCheckResult(
            hostname="localhost",
            port=8000,
            reachable=True,
            latency_ms=1.5,
            error=None,
        )
        with (
            patch(
                "app.services.report.resolve_hostname",
                return_value=["127.0.0.1"],
            ) as resolve,
            patch(
                "app.services.report.check_tcp_connectivity",
                return_value=tcp_result,
            ) as check_tcp,
        ):
            report = create_diagnostic_report("LOCALHOST.", 8000)

        self.assertEqual(report.hostname, "localhost")
        self.assertEqual(report.resolved_addresses, ["127.0.0.1"])
        self.assertIs(report.tcp_result, tcp_result)
        resolve.assert_called_once_with("localhost")
        check_tcp.assert_called_once_with("localhost", 8000)

    def test_stops_when_dns_resolution_fails(self) -> None:
        with (
            patch(
                "app.services.report.resolve_hostname",
                side_effect=DNSResolutionError("Could not resolve hostname."),
            ),
            patch("app.services.report.check_tcp_connectivity") as check_tcp,
        ):
            with self.assertRaises(DNSResolutionError):
                create_diagnostic_report("missing.example", 8000)

        check_tcp.assert_not_called()

    def test_rejects_invalid_port_before_dns_lookup(self) -> None:
        with patch("app.services.report.resolve_hostname") as resolve:
            with self.assertRaises(ValueError):
                create_diagnostic_report("localhost", 65536)

        resolve.assert_not_called()
