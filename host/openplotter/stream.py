"""Single outstanding command on FluidNC's plain TCP/Telnet service."""

import socket
import sys
from select import select
from time import monotonic, sleep


class Controller:
    def __init__(self, connection):
        self.sock = connection
        self.lines = connection.makefile("rb")

    def receive(self, deadline):
        if monotonic() > deadline:
            raise TimeoutError("controller did not respond")
        data = self.lines.readline(4096)
        if not data or not data.endswith(b"\n"):
            raise ConnectionError(
                "controller disconnected or sent an incomplete response"
            )
        line = data.decode("ascii", errors="replace").strip()
        if line.lower().startswith(("error", "alarm", "grbl", "[msg:err")):
            raise RuntimeError(line)
        return line

    def wait_idle(self):
        deadline = monotonic() + 60
        while True:
            self.sock.sendall(b"?")
            while True:
                line = self.receive(deadline)
                if line.startswith("<"):
                    break
            if line.startswith("<Idle|"):
                return line
            if not line.startswith(("<Run|", "<Jog|")):
                raise RuntimeError(f"unexpected state: {line}")
            sleep(0.1)

    def console(self):
        if not sys.stdin.isatty() or not select([sys.stdin], [], [], 0)[0]:
            return
        choice = input().strip().lower()
        if choice == "abort":
            raise KeyboardInterrupt
        if choice != "pause":
            return
        self.sock.sendall(b"!")
        if input("Hold requested. Enter to resume, anything else to abort: "):
            raise KeyboardInterrupt
        self.sock.sendall(b"~")

    def send(self, commands, interactive=False):
        for line in commands:
            if interactive:
                self.console()
            self.sock.sendall(line.encode("ascii") + b"\n")
            deadline = monotonic() + 30
            while self.receive(deadline) != "ok":
                pass
        self.wait_idle()


def stream(address, jobs):
    with socket.create_connection((address, 23), timeout=15) as sock:
        device = Controller(sock)
        try:
            status = device.wait_idle()
            fields = dict(
                field.split(":", 1)
                for field in status.strip("<>").split("|")[1:]
                if ":" in field
            )
            coords = fields.get("MPos", "").split(",")
            if len(coords) < 3 or not all(
                abs(float(v) - goal) < 0.05 for v, goal in zip(coords, (2, 0, 4))
            ):
                raise RuntimeError(
                    f"home and load first, expected MPos 2,0,4: {status}"
                )
            for layer, commands in jobs:
                input(
                    f"Fit pen {layer.number} ({layer.color}). Enter to plot, Ctrl-C to cancel. "
                )
                print(
                    "Type pause or abort and Enter between commands. Ctrl-C requests immediate hold."
                )
                device.send(commands, True)
        except KeyboardInterrupt:
            sock.sendall(b"!")
            try:
                if input("Hold requested. Type RESET to discard the job: ") == "RESET":
                    sock.sendall(b"\x18")
            finally:
                raise SystemExit(
                    "Job interrupted. Check the pen and re-home before a new run."
                ) from None
        except (OSError, RuntimeError, EOFError):
            try:
                sock.sendall(b"!")
            except OSError:
                pass
            raise
        finally:
            device.lines.close()
