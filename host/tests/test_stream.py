import socket
import unittest
from unittest.mock import MagicMock, patch

from openplotter.job import Layer
from openplotter.stream import Controller, stream

PARKED = b"<Idle|MPos:2.000,0.000,4.000|FS:0,0>\r\n"
RUNNING = b"<Run|MPos:4.000,2.000,0.000>\r\n"
JOB = (Layer(1, "black", []), ["G21"])


def link(*responses):
    sock = MagicMock()
    sock.__enter__.return_value = sock
    sock.recv.side_effect = responses
    return sock


def writes(sock):
    return [call.args[0] for call in sock.sendall.call_args_list]


class Stream(unittest.TestCase):
    def test_probe_delayed_dwell(self):
        sock = link(TimeoutError(), RUNNING, TimeoutError(), b"ok\r\n" + PARKED, PARKED)
        Controller(sock).send(["G4 P0.080"])
        self.assertEqual(writes(sock), [b"G4 P0.080\n", b"?", b"?", b"?"])

    def test_unresponsive(self):
        sock = link(TimeoutError(), TimeoutError())
        with self.assertRaises(TimeoutError):
            Controller(sock).send(["G21", "G90"])
        self.assertEqual(writes(sock), [b"G21\n", b"?"])

    def test_interrupted_frame(self):
        sock = link(b"o", TimeoutError(), b"k\r\n<Run|MPos:2,0,0>\r\n", PARKED)
        Controller(sock).send(["G4 P0.080"])
        self.assertEqual(writes(sock), [b"G4 P0.080\n", b"?", b"?"])

    def test_unexpected_status(self):
        for response in (
            b"<Alarm|MPos:2,0,4>\r\n",
            b"<Hold:1|MPos:2,0,4>\r\n",
            b"Grbl 3.0 [FluidNC]\r\n",
            b"[MSG:ERR: controller]\r\n",
        ):
            sock = link(response)
            with self.assertRaises(RuntimeError):
                Controller(sock).send(["G21", "G90"])
            self.assertEqual(writes(sock), [b"G21\n"])

    def test_changed_position_after_pen_prompt(self):
        for response in (
            RUNNING,
            b"<Idle|MPos:2,0,0>\r\n",
            b"<Idle|WPos:2,0,4>\r\n",
            b"<Idle|MPos:2,0,4\n",
            b"<Idle|MPos:NaN,0,4>\n",
        ):
            sock = link(PARKED, response)
            with (
                patch("socket.create_connection", return_value=sock),
                patch("builtins.input"),
                self.assertRaises(RuntimeError),
            ):
                stream("example", [JOB])
            self.assertEqual(writes(sock), [b"?", b"?"])

    def test_park_required_to_change_pen(self):
        sock = link(b"ok\r\n<Idle|MPos:2,0,0>\r\n")
        with self.assertRaisesRegex(RuntimeError, "home and load"):
            Controller(sock).send(["G21"])

    def test_hold_waits_for_deceleration(self):
        sock = link(b"<Hold:1|MPos:1,2,3>\n", b"<Hold:0|MPos:1,2,3>\n")
        with (
            patch("sys.stdin.isatty", return_value=True),
            patch("openplotter.stream.select", return_value=([1], [], [])),
            patch("builtins.input", side_effect=["pause", ""]),
        ):
            Controller(sock).console()
        self.assertEqual(writes(sock), [b"!", b"?", b"?", b"~"])

    def test_local_socket(self):
        client, server = socket.socketpair()
        with server, client:
            try:
                server.sendall(b"ok\r\n" + PARKED)
            except PermissionError:
                self.skipTest("local socket writes blocked by sandbox")
            Controller(client).send(["G21"])
            client.shutdown(socket.SHUT_WR)
            with server.makefile("rb") as commands:
                self.assertEqual(commands.read(), b"G21\n?")

    def test_stop_at_pen_prompt(self):
        sock = link(PARKED)
        with (
            patch("socket.create_connection", return_value=sock),
            patch("builtins.input", side_effect=KeyboardInterrupt),
            self.assertRaises(SystemExit),
        ):
            stream("example", [JOB])
        self.assertEqual(writes(sock), [b"?"])

    def test_error_requests_hold_without_retry(self):
        sock = link(PARKED, PARKED, b"error:9\n")
        with (
            patch("socket.create_connection", return_value=sock),
            patch("builtins.input"),
            patch("builtins.print"),
            patch("sys.stdin.isatty", return_value=False),
            self.assertRaises(RuntimeError),
        ):
            stream("example", [JOB])
        self.assertEqual(writes(sock), [b"?", b"?", b"G21\n", b"!"])
