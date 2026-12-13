"""Studio HTTP contract. Protocol tests also run without permission to bind sockets."""

import json
import socket
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.client import HTTPConnection, HTTPResponse
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore, Thread
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

from openplotter import studio


class Wire:
    """One raw HTTP transaction, including duplicate and malformed headers."""

    def __init__(self, data):
        self.data = data
        self.response = BytesIO()

    def makefile(self, *args):
        return BytesIO(self.data)

    def settimeout(self, timeout):
        self.timeout = timeout

    def sendall(self, data):
        self.response.write(data)


class Protocol(unittest.TestCase):
    def setUp(self):
        self.server = SimpleNamespace(
            authority="127.0.0.1:48201",
            origin="http://127.0.0.1:48201",
            slot=BoundedSemaphore(1),
        )
        self.headers = [
            ("Host", self.server.authority),
            ("Origin", self.server.origin),
            ("X-OpenPlotter", "1"),
            ("Content-Type", "application/json"),
            ("Content-Length", "2"),
        ]
        self.zip = b"PK\x03\x04artifact"

        def mock(action, raw):
            obj = studio.payload(raw)
            if obj.get("bad"):
                raise ValueError("Invalid SVG paths")
            return self.zip if action == "export" else studio.encode({"result": obj})

        stub = patch.object(studio, "prepare", side_effect=mock)
        self.prepare = stub.start()
        self.addCleanup(stub.stop)

    def request(
        self, path="/preview", *, method="POST", headers=None, body=b"{}", code=200
    ):
        if headers is None:
            headers = self.headers[:-1] + [("Content-Length", str(len(body)))]
        fields = "".join(f"{k}: {v}\r\n" for k, v in headers)
        wire = Wire(f"{method} {path} HTTP/1.1\r\n{fields}\r\n".encode("ascii") + body)
        studio.Handler(wire, ("127.0.0.1", 1234), self.server)
        response = HTTPResponse(Wire(wire.response.getvalue()))
        response.begin()
        data = response.read()
        self.assertEqual(response.status, code, data[:100])
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertIn("default-src 'none'", response.headers["Content-Security-Policy"])
        self.assertNotIn("unsafe-inline", response.headers["Content-Security-Policy"])
        self.assertNotIn("Access-Control-Allow-Origin", response.headers)
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response.headers["Content-Length"], str(len(data)))
        if code >= 400:
            self.assertEqual(set(json.loads(data)), {"error"})
        return response.headers, data

    def test_asset_whitelist(self):
        with TemporaryDirectory() as name, patch.object(studio, "UI", Path(name)):
            for url, (filename, mime) in studio.FILES.items():
                target = Path(name) / filename
                target.write_bytes(b"file")
                h, b = self.request(
                    url, method="GET", headers=self.headers[:1], body=b""
                )
                self.assertEqual((b, h["Content-Type"]), (b"file", mime))
            for path in (
                "/index.html",
                "//app.js",
                "/?x=1",
                "/../studio.py",
                "/%2e%2e/studio.py",
                "/preview",
                "/favicon.ico",
            ):
                self.request(path, method="GET", code=404)
            self.request("/", method="GET", headers=[("Host", "localhost")], code=403)
            self.request(
                "/",
                method="GET",
                headers=self.headers[:1] + [("Origin", "null")],
                code=403,
            )
            self.request("/", code=404)
            self.request(method="OPTIONS", code=501)
            self.prepare.assert_not_called()

    def test_exact_authority_origin_and_marker(self):
        for i, other in enumerate(
            ("127.0.0.1:48202", "http://127.0.0.1:48201/", "yes")
        ):
            key = self.headers[i][0]
            for variants in ([], [(key, other)], [self.headers[i]] * 2):
                with self.subTest(field=key, variants=variants):
                    self.request(
                        headers=self.headers[:i] + variants + self.headers[i + 1 :],
                        code=403,
                    )
        for origin in (
            "null",
            "http://localhost:48201",
            "https://127.0.0.1:48201",
            "http://127.0.0.1:48201.example",
        ):
            self.request(
                headers=[self.headers[0], ("Origin", origin), *self.headers[2:]],
                code=403,
            )
        self.prepare.assert_not_called()

    def test_strict_framing(self):
        for value, status in [
            ("", 400),
            ("0", 400),
            ("3", 400),
            ("-1", 400),
            ("+2", 400),
            ("2,2", 400),
            ("9" * 50, 413),
            (str(studio.MAX_BODY + 1), 413),
        ]:
            self.request(
                headers=[*self.headers[:-1], ("Content-Length", value)], code=status
            )
        self.request(headers=self.headers[:-1], code=411)
        for extra, code in [
            (("Content-Length", "2"), 400),
            (("Expect", "100-continue"), 400),
            (("Transfer-Encoding", "chunked"), 400),
            (("Content-Encoding", "gzip"), 400),
            (("Content-Type", "application/json"), 415),
        ]:
            self.request(headers=[*self.headers, extra], code=code)
        for ct in (
            "text/plain",
            "application/json; charset=utf-16",
            "application/x-www-form-urlencoded",
        ):
            self.request(
                headers=[*self.headers[:3], ("Content-Type", ct), self.headers[-1]],
                code=415,
            )
        self.prepare.assert_not_called()

    def test_json_and_response(self):
        for data in (
            b"[]",
            b"null",
            b'{"x":1,"x":2}',
            b'{"x":1e9999}',
            b'{"x":NaN}',
            b'{"x":Infinity}',
            b"{",
            b"\xff",
            b"[" * 1500 + b"]" * 1500,
        ):
            self.request(body=data, code=400)
        _, body = self.request(body=b'{"bad":true}', code=400)
        self.assertEqual(json.loads(body), {"error": "Invalid SVG paths"})
        request = {"name": "Snow \u2603.svg"}
        _, body = self.request(body=json.dumps(request, ensure_ascii=False).encode())
        self.assertEqual(json.loads(body), {"result": request})
        h, body = self.request(
            "/export",
            headers=[
                *self.headers[:3],
                ("Content-Type", "Application/JSON; charset=UTF-8"),
                self.headers[-1],
            ],
        )
        self.assertEqual(body, self.zip)
        self.assertEqual(h["Content-Type"], "application/zip")
        self.assertIn("attachment", h["Content-Disposition"])

    def test_limits_and_slot_recovery(self):
        with self.server.slot:
            self.request(code=503)
        self.prepare.assert_not_called()
        original = self.prepare.side_effect
        for exc, code in [
            (subprocess.TimeoutExpired("worker", 10), 504),
            (studio.PreparationError("Too large"), 422),
            (OSError("/private"), 500),
        ]:
            self.prepare.side_effect = exc
            _, body = self.request(code=code)
            self.assertNotIn(b"/private", body)
        self.prepare.side_effect = original
        self.request()


class Worker(unittest.TestCase):
    def test_worker_limits(self):
        with patch.object(studio.subprocess, "run") as call:
            for code, exc in [
                (2, ValueError),
                (3, studio.PreparationError),
                (1, studio.PreparationError),
            ]:
                call.return_value = subprocess.CompletedProcess(
                    [], code, stdout=b"bad SVG"
                )
                with self.assertRaises(exc):
                    studio.prepare("preview", b"{}")
            self.assertEqual(call.call_args.kwargs["timeout"], studio.PREPARE_SECONDS)
            for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
                self.assertEqual(call.call_args.kwargs["env"][key], "1")
            with (
                patch.object(studio, "MAX_RESULT", 1),
                self.assertRaises(studio.PreparationError),
            ):
                call.return_value = subprocess.CompletedProcess([], 0, stdout=b"{}")
                studio.prepare("preview", b"{}")

    def test_launcher(self):
        with (
            patch.object(studio, "Studio") as server,
            patch.object(studio.webbrowser, "open") as browser,
            redirect_stdout(StringIO()) as output,
            redirect_stderr(StringIO()),
        ):
            app = server.return_value.__enter__.return_value
            app.origin = "http://127.0.0.1:12345"
            app.serve_forever.side_effect = KeyboardInterrupt
            self.assertEqual(studio.main(["--no-browser"]), 0)
            server.assert_called_with(0)
            browser.assert_not_called()
            self.assertIn(app.origin, output.getvalue())
            self.assertEqual(studio.main(["--port", "12345"]), 0)
            browser.assert_called_once_with(app.origin + "/")
            with self.assertRaises(SystemExit):
                studio.main(["--port", "65536"])


class Live(unittest.TestCase):
    def test_landfall_over_loopback(self):
        try:
            http = studio.Studio()
        except PermissionError:
            self.skipTest("sandbox disallows IPv4 loopback")
        with http:
            self.assertEqual(http.server_address[0], "127.0.0.1")
            thread = Thread(target=http.serve_forever, kwargs={"poll_interval": 0.05})
            thread.start()
            try:

                def request(method, path, body=None):
                    with_connection = HTTPConnection(
                        *http.server_address, timeout=studio.PREPARE_SECONDS + 10
                    )
                    try:
                        with_connection.request(
                            method,
                            path,
                            body,
                            headers={
                                "Origin": http.origin,
                                "X-OpenPlotter": "1",
                                "Content-Type": "application/json",
                            },
                        )
                        response = with_connection.getresponse()
                        return response.status, response.read()
                    finally:
                        with_connection.close()

                code, svg = request("GET", "/example.svg")
                self.assertEqual(code, 200)
                raw = studio.encode(
                    {"jobs": [{"name": "Landfall.svg", "svg": svg.decode()}]}
                )
                code, data = request("POST", "/preview", raw)
                self.assertEqual(code, 200, data[:200])
                self.assertTrue(json.loads(data)["jobs"])
                code, data = request("POST", "/export", raw)
                self.assertEqual(code, 200, data[:200])
                with ZipFile(BytesIO(data)) as archive:
                    self.assertTrue(
                        {"page01.nc", "page01.png", "run.txt"}
                        <= set(archive.namelist())
                    )
                code, data = request("POST", "/preview", b"{}")
                self.assertEqual(code, 400)
                self.assertIn("error", json.loads(data))
                with (
                    patch.object(studio, "READ_SECONDS", 0.2),
                    socket.create_connection(http.server_address, timeout=2) as conn,
                ):
                    conn.sendall(b"POST /preview HTTP/1.1\r\n")
                    self.assertEqual(conn.recv(1), b"")
            finally:
                http.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
