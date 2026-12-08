import socket
import unittest
from unittest.mock import patch

from app.services.tcp import check_tcp_connectivity


class TCPConnectivityTests(unittest.TestCase):
    def test_connects_to_a_local_listener(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]

            result = check_tcp_connectivity("127.0.0.1", port)

        self.assertTrue(result.reachable)
        self.assertIsNone(result.error)
        self.assertGreaterEqual(result.latency_ms, 0)

    def test_reports_connection_refused(self) -> None:
        with patch(
            "app.services.tcp.socket.create_connection",
            side_effect=ConnectionRefusedError,
        ) as create_connection:
            result = check_tcp_connectivity("localhost", 8000)

        create_connection.assert_called_once_with(("localhost", 8000), timeout=2.0)
        self.assertFalse(result.reachable)
        self.assertEqual(result.error, "Connection refused.")

    def test_rejects_invalid_port_without_connecting(self) -> None:
        with patch("app.services.tcp.socket.create_connection") as create_connection:
            with self.assertRaises(ValueError):
                check_tcp_connectivity("localhost", 65536)

        create_connection.assert_not_called()
