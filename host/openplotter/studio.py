"""Local, offline drawing preparation. Run with python -m openplotter.studio."""

import argparse
import json
import math
import os
import socket
import subprocess
import sys
import webbrowser
from contextlib import redirect_stdout, suppress
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import ThreadingMixIn
from threading import BoundedSemaphore, Timer

UI = Path(__file__).with_name("ui")
FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/example.svg": ("example.svg", "image/svg+xml"),
}
ACTIONS = {"/preview": "preview", "/export": "export"}
MAX_BODY = 5 * 1024**2
MAX_RESULT = 32 * 1024**2
MAX_CONNECTIONS = 8
READ_SECONDS = 10
PREPARE_SECONDS = 45
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; "
    "img-src 'self' data: blob:; connect-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)


class PreparationError(Exception):
    """Internal error with a public, path-free message."""


def encode(value):
    return json.dumps(value, allow_nan=False, separators=(",", ":")).encode("ascii")


def unique(fields):
    obj = dict(fields)
    if len(fields) != len(obj):
        raise ValueError("Duplicate JSON field")
    return obj


def finite(value):
    x = float(value)
    if not math.isfinite(x):
        raise ValueError("Expected a finite number")
    return x


def payload(raw):
    try:
        obj = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=unique,
            parse_constant=finite,
            parse_float=finite,
        )
    except (ValueError, RecursionError):
        raise ValueError("Invalid UTF-8 JSON") from None
    if type(obj) is not dict:
        raise ValueError("Expected a JSON object")
    return obj


def worker(action):
    """One fresh process per drawing. Only the result travels on stdout."""
    if sys.platform.startswith("linux"):
        import resource

        mem = 1536 * 1024**2
        _, hard = resource.getrlimit(resource.RLIMIT_AS)
        limit = min(mem, hard) if hard != resource.RLIM_INFINITY else mem
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    try:
        raw = sys.stdin.buffer.read(MAX_BODY + 1)
        if len(raw) > MAX_BODY:
            return 3
        obj = payload(raw)
        with redirect_stdout(sys.stderr):
            from .prepare_ui import process

            result = process(action, obj)
            if action == "preview" and type(result) is dict:
                data = encode(result)
            elif action == "export" and isinstance(result, bytes):
                data = result
            else:
                return 1
        if len(data) > MAX_RESULT:
            return 3
        sys.stdout.buffer.write(data)
        return 0
    except ValueError as exc:
        sys.stdout.buffer.write(str(exc)[:4096].encode("utf-8", "replace"))
        return 2
    except MemoryError:
        return 3


def prepare(action, raw):
    # No user-provided commands, paths, or shell. Isolate native parser memory
    # and restore all process globals between requests, even after a timeout.
    env = dict(
        os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1"
    )
    child = subprocess.run(
        [sys.executable, "-m", "openplotter.studio", "--worker", action],
        input=raw,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=PREPARE_SECONDS,
        env=env,
        check=False,
    )
    if child.returncode == 2:
        raise ValueError(child.stdout.decode("utf-8", "replace"))
    if child.returncode == 3 or len(child.stdout) > MAX_RESULT:
        raise PreparationError("Drawing exceeds preparation limits")
    if child.returncode != 0:
        raise PreparationError("Could not prepare drawing")
    return child.stdout


class Handler(BaseHTTPRequestHandler):
    # HTTP/1.0 closes every connection. No pipelined second request.
    server_version = "OpenPlotter"
    sys_version = ""

    def log_message(self, *args):
        # No file names or request targets in the console.
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(READ_SECONDS)
        # Socket timeouts alone reset on every byte. Bound the complete read.
        self.guard = Timer(READ_SECONDS, self.expire)
        self.guard.daemon = True
        self.guard.start()

    def expire(self):
        with suppress(OSError):
            self.connection.shutdown(socket.SHUT_RDWR)

    def finish(self):
        self.guard.cancel()
        super().finish()

    def reply(self, status, body, mime="application/json; charset=utf-8"):
        self.guard.cancel()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Connection", "close")
        if mime == "application/zip":
            self.send_header(
                "Content-Disposition", 'attachment; filename="openplotter.zip"'
            )
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def error(self, status, message):
        self.reply(status, encode({"error": message}))

    def send_error(self, code, message=None, explain=None):
        # Includes unknown methods and malformed HTTP from the stdlib parser.
        self.error(code, self.responses.get(code, ("Request rejected",))[0])

    def allowed(self, post=False):
        origins = self.headers.get_all("Origin", [])
        if self.headers.get_all("Host") != [self.server.authority] or (
            (post or origins) and origins != [self.server.origin]
        ):
            self.error(403, "Local studio origin required")
            return False
        # BaseHTTPRequestHandler canonicalises a leading // before dispatch.
        if self.requestline.split()[1] != self.path:
            self.error(404, "Unknown path")
            return False
        return True

    def do_GET(self):
        if not self.allowed():
            return
        if self.path not in FILES:
            return self.error(404, "Unknown path")
        filename, mime = FILES[self.path]
        try:
            file = UI / filename
            if file.is_symlink() or not file.is_file():
                return self.error(404, "Missing studio asset")
            data = file.read_bytes()
        except OSError:
            return self.error(500, "Could not read studio asset")
        self.reply(200, data, mime)

    def do_POST(self):
        if not self.allowed(post=True):
            return
        if self.path not in ACTIONS:
            return self.error(404, "Unknown path")
        if self.headers.get_all("X-OpenPlotter") != ["1"]:
            return self.error(403, "Missing studio header")
        if any(
            k in self.headers
            for k in ("Transfer-Encoding", "Content-Encoding", "Expect")
        ):
            return self.error(400, "Unsupported request encoding")
        types = self.headers.get_all("Content-Type", [])
        if len(types) != 1 or [p.strip() for p in types[0].lower().split(";")] not in (
            ["application/json"],
            ["application/json", "charset=utf-8"],
        ):
            return self.error(415, "Expected application/json")
        lengths = self.headers.get_all("Content-Length", [])
        if not lengths:
            return self.error(411, "Content-Length required")
        if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdecimal():
            return self.error(400, "Invalid Content-Length")
        if len(lengths[0]) > 10 or int(lengths[0]) > MAX_BODY:
            return self.error(413, "Maximum request size is 5 MiB")
        size = int(lengths[0])
        if size == 0:
            return self.error(400, "Empty request")
        raw = self.rfile.read(size)
        self.guard.cancel()
        if len(raw) != size:
            return self.error(400, "Truncated request")
        if not self.server.slot.acquire(blocking=False):
            return self.error(503, "Studio busy. Try again shortly.")
        try:
            action = ACTIONS[self.path]
            data = prepare(action, raw)
        except ValueError as exc:
            return self.error(400, str(exc))
        except subprocess.TimeoutExpired:
            return self.error(504, "Preparation timed out")
        except PreparationError as exc:
            return self.error(422, str(exc))
        except OSError:
            return self.error(500, "Could not start preparation")
        finally:
            self.server.slot.release()
        if action == "export":
            self.reply(200, data, "application/zip")
        else:
            self.reply(200, data)


class Studio(ThreadingMixIn, HTTPServer):
    """Bind IPv4 loopback only. Limit idle browser sockets and native jobs separately."""

    request_queue_size = MAX_CONNECTIONS

    def __init__(self, port=0):
        super().__init__(("127.0.0.1", port), Handler)
        self.authority = "127.0.0.1" + (
            "" if self.server_port == 80 else f":{self.server_port}"
        )
        self.origin = "http://" + self.authority
        self.connections = BoundedSemaphore(MAX_CONNECTIONS)
        self.slot = BoundedSemaphore(1)

    def process_request(self, request, client_address):
        if not self.connections.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.connections.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.connections.release()

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(request, client_address)


def main(argv=None):
    parser = argparse.ArgumentParser(description="OpenPlotter local drawing studio")
    parser.add_argument(
        "--port", type=int, default=0, help="Loopback port, default chooses a free port"
    )
    parser.add_argument(
        "--no-browser", action="store_true", help="Print the URL without opening it"
    )
    parser.add_argument("--worker", choices=ACTIONS.values(), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.worker:
        return worker(args.worker)
    if not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")
    try:
        with Studio(args.port) as http:
            address = http.origin + "/"
            print("OpenPlotter Studio", address, "   Ctrl-C to stop", flush=True)
            if not args.no_browser:
                with suppress(webbrowser.Error, OSError):
                    webbrowser.open(address)
            http.serve_forever()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        parser.exit(1, f"Cannot start local studio ({exc})\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
