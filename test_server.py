"""HTTP integration tests for the local readiness API server."""

import http.client
import json
import socket
import threading
import unittest

import server


class ReadinessServerTests(unittest.TestCase):
    HOST = "127.0.0.1"
    TIMEOUT = 3

    @classmethod
    def setUpClass(cls):
        cls.http_server = server.create_server(0)
        cls.port = cls.http_server.server_address[1]
        cls.thread = threading.Thread(target=cls.http_server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.http_server.shutdown()
        cls.http_server.server_close()
        cls.thread.join(timeout=cls.TIMEOUT)

    def _request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection(
            self.HOST, self.port, timeout=self.TIMEOUT
        )
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            raw_body = response.read()
            self.assertEqual(response.getheader("Content-Type"), "application/json")
            self.assertEqual(response.getheader("Content-Length"), str(len(raw_body)))
            return response.status, json.loads(raw_body)
        finally:
            connection.close()

    def _scenario(self, **overrides):
        scenario = {
            "title": "Synthetic public routing assistant",
            "contains_sensitive_data": False,
            "makes_adverse_decision": False,
            "human_review": True,
            "source_verified": True,
        }
        scenario.update(overrides)
        return json.dumps(scenario).encode()

    def test_health_get_returns_ok(self):
        status, payload = self._request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload, {"status": "ok"})

    def test_low_risk_post_returns_ready_for_pilot(self):
        status, payload = self._request(
            "POST", "/evaluate", self._scenario(), {"Content-Type": "application/json"}
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "READY_FOR_PILOT")

    def test_sensitive_data_post_returns_review_required(self):
        status, payload = self._request(
            "POST", "/evaluate", self._scenario(contains_sensitive_data=True),
            {"Content-Type": "application/json"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "REVIEW_REQUIRED")

    def test_adverse_decision_post_returns_not_ready(self):
        status, payload = self._request(
            "POST", "/evaluate", self._scenario(makes_adverse_decision=True),
            {"Content-Type": "application/json"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "NOT_READY")

    def test_malformed_json_returns_400(self):
        status, payload = self._request(
            "POST", "/evaluate", b"{", {"Content-Type": "application/json"}
        )
        self.assertEqual(status, 400)
        self.assertIn("error", payload)

    def test_non_object_json_returns_400(self):
        status, payload = self._request(
            "POST", "/evaluate", b"[]", {"Content-Type": "application/json"}
        )
        self.assertEqual(status, 400)
        self.assertIn("error", payload)

    def test_incorrect_content_type_returns_415(self):
        status, payload = self._request(
            "POST", "/evaluate", self._scenario(), {"Content-Type": "text/plain"}
        )
        self.assertEqual(status, 415)
        self.assertIn("error", payload)

    def test_unknown_path_returns_404(self):
        status, payload = self._request("GET", "/synthetic-unknown")
        self.assertEqual(status, 404)
        self.assertIn("error", payload)

    def test_get_evaluate_returns_405_allow_post(self):
        connection = http.client.HTTPConnection(
            self.HOST, self.port, timeout=self.TIMEOUT
        )
        try:
            connection.request("GET", "/evaluate")
            response = connection.getresponse()
            raw_body = response.read()
            self.assertEqual(response.getheader("Content-Type"), "application/json")
            self.assertEqual(response.getheader("Content-Length"), str(len(raw_body)))
            self.assertEqual(response.status, 405)
            self.assertEqual(response.getheader("Allow"), "POST")
            self.assertIn("error", json.loads(raw_body))
        finally:
            connection.close()

    def test_oversized_post_returns_413(self):
        body = self._scenario(title="x" * (17 * 1024))
        status, payload = self._request(
            "POST", "/evaluate", body, {"Content-Type": "application/json"}
        )
        self.assertEqual(status, 413)
        self.assertIn("error", payload)

    def test_post_missing_content_type_returns_415(self):
        body = self._scenario()
        request = (
            b"POST /evaluate HTTP/1.0\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Length: " + str(len(body)).encode("ascii") + b"\r\n"
            b"\r\n" + body
        )
        with socket.create_connection(
            (self.HOST, self.port), timeout=self.TIMEOUT
        ) as sock:
            sock.sendall(request)
            response = http.client.HTTPResponse(sock)
            try:
                response.begin()
                raw_body = response.read()
                self.assertEqual(response.status, 415)
                self.assertEqual(
                    response.getheader("Content-Type"), "application/json"
                )
                self.assertEqual(
                    response.getheader("Content-Length"), str(len(raw_body))
                )
                self.assertIn("error", json.loads(raw_body))
            finally:
                response.close()

    def test_post_missing_content_length_returns_400(self):
        request = (
            b"POST /evaluate HTTP/1.0\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"\r\n"
        )
        with socket.create_connection(
            (self.HOST, self.port), timeout=self.TIMEOUT
        ) as sock:
            sock.sendall(request)
            response = http.client.HTTPResponse(sock)
            try:
                response.begin()
                raw_body = response.read()
                self.assertEqual(response.status, 400)
                self.assertEqual(
                    response.getheader("Content-Type"), "application/json"
                )
                self.assertEqual(
                    response.getheader("Content-Length"), str(len(raw_body))
                )
                self.assertIn("error", json.loads(raw_body))
            finally:
                response.close()

    def test_post_zero_content_length_returns_400(self):
        request = (
            b"POST /evaluate HTTP/1.0\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: 0\r\n"
            b"\r\n"
        )
        with socket.create_connection(
            (self.HOST, self.port), timeout=self.TIMEOUT
        ) as sock:
            sock.sendall(request)
            response = http.client.HTTPResponse(sock)
            try:
                response.begin()
                raw_body = response.read()
                self.assertEqual(response.status, 400)
                self.assertEqual(
                    response.getheader("Content-Type"), "application/json"
                )
                self.assertEqual(
                    response.getheader("Content-Length"), str(len(raw_body))
                )
                self.assertIn("error", json.loads(raw_body))
            finally:
                response.close()

    def test_post_negative_content_length_returns_400(self):
        request = (
            b"POST /evaluate HTTP/1.0\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: -1\r\n"
            b"\r\n"
        )
        with socket.create_connection(
            (self.HOST, self.port), timeout=self.TIMEOUT
        ) as sock:
            sock.sendall(request)
            response = http.client.HTTPResponse(sock)
            try:
                response.begin()
                raw_body = response.read()
                self.assertEqual(response.status, 400)
                self.assertEqual(
                    response.getheader("Content-Type"), "application/json"
                )
                self.assertEqual(
                    response.getheader("Content-Length"), str(len(raw_body))
                )
                self.assertIn("error", json.loads(raw_body))
            finally:
                response.close()

    def test_post_invalid_utf8_returns_400(self):
        status, payload = self._request(
            "POST",
            "/evaluate",
            b'{"title":"\xff"}',
            {"Content-Type": "application/json"},
        )
        self.assertEqual(status, 400)
        self.assertIn("error", payload)

    def test_post_nonstandard_json_constants_returns_400(self):
        for literal in (b"NaN", b"Infinity", b"-Infinity"):
            with self.subTest(literal=literal):
                body = b'{"contains_sensitive_data":' + literal + b"}"
                status, payload = self._request(
                    "POST",
                    "/evaluate",
                    body,
                    {"Content-Type": "application/json"},
                )
                self.assertEqual(status, 400)
                self.assertIn("error", payload)

    def test_post_duplicate_content_length_returns_400(self):
        body = b"{}"
        length = str(len(body)).encode("ascii")
        request = (
            b"POST /evaluate HTTP/1.0\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: " + length + b"\r\n"
            b"Content-Length: " + length + b"\r\n"
            b"\r\n" + body
        )
        with socket.create_connection(
            (self.HOST, self.port), timeout=self.TIMEOUT
        ) as sock:
            sock.sendall(request)
            response = http.client.HTTPResponse(sock)
            try:
                response.begin()
                raw_body = response.read()
                self.assertEqual(response.status, 400)
                self.assertEqual(
                    response.getheader("Content-Type"), "application/json"
                )
                self.assertEqual(
                    response.getheader("Content-Length"), str(len(raw_body))
                )
                self.assertIn("error", json.loads(raw_body))
            finally:
                response.close()

    def test_local_http_server_rejects_wildcard_bind(self):
        with self.assertRaises(ValueError):
            server.LocalHTTPServer(("0.0.0.0", 0))


if __name__ == "__main__":
    unittest.main()
