"""Single outstanding command on FluidNC's plain TCP/Telnet service."""

import socket
import sys
import time
from select import select

POLL_SECONDS = 5
MAX_ACK_SECONDS = 300


def require_park(status):
    fields = dict(
        field.split(":", 1) for field in status[1:-1].split("|")[1:] if ":" in field
    )
    try:
        coords = tuple(map(float, fields.get("MPos", "").split(",")))
    except ValueError:
        coords = ()
    if len(coords) != 3 or not all(
        abs(v - goal) < 0.05 for v, goal in zip(coords, (2, 0, 4))
    ):
        raise RuntimeError(f"home and load first, expected MPos 2,0,4: {status}")


class Controller:
    def __init__(self, connection, *, clock=time):
        self.clock = clock
        self.sock = connection
        # Keep partial lines across timeouts. A socket.makefile() reader becomes
        # unusable after the first timeout, even if motion is still progressing.
        self.buffer = bytearray()

    def receive(self, deadline):
        while b"\n" not in self.buffer:
            remaining = deadline - self.clock.monotonic()
            if remaining <= 0:
                raise TimeoutError("controller did not respond")
            self.sock.settimeout(remaining)
            data = self.sock.recv(4096)
            if not data:
                raise ConnectionError(
                    "controller disconnected or sent an incomplete response"
                )
            self.buffer.extend(data)
            if len(self.buffer) > 4096 and b"\n" not in self.buffer[:4096]:
                raise ConnectionError("overlong controller response")
        data, _, self.buffer = self.buffer.partition(b"\n")
        line = data.decode("ascii", errors="replace").strip()
        if line.lower().startswith(("error", "alarm", "grbl", "[msg:err")):
            raise RuntimeError(line)
        if line.startswith("<") and not line.endswith(">"):
            raise RuntimeError(f"incomplete status: {line}")
        return line

    def wait_state(self, target, allowed=()):
        deadline = self.clock.monotonic() + 15
        while True:
            self.sock.sendall(b"?")
            while True:
                line = self.receive(deadline)
                if line == "ok":
                    raise RuntimeError("unexpected acknowledgement")
                if line.startswith("<"):
                    break
            state = line[1:].partition("|")[0]
            if state == target:
                return line
            if state not in allowed:
                raise RuntimeError(f"unexpected state: {line}")
            self.clock.sleep(0.1)

    def wait_ack(self):
        # G4 drains the planner first. A queue of fifteen page diagonals at
        # 20 mm/s can take over four minutes. Check liveness without replay.
        limit = self.clock.monotonic() + MAX_ACK_SECONDS
        deadline = self.clock.monotonic() + POLL_SECONDS
        probing = acknowledged = False
        while self.clock.monotonic() < limit:
            try:
                line = self.receive(min(deadline, limit))
            except TimeoutError:
                if probing or self.clock.monotonic() >= limit:
                    raise TimeoutError("missing controller response") from None
                self.sock.sendall(b"?")
                probing = True
                deadline = self.clock.monotonic() + POLL_SECONDS
                continue
            if line.startswith("<"):
                if not line.startswith(("<Run|", "<Idle|")):
                    raise RuntimeError(f"unexpected state: {line}")
                probing = False
                deadline = self.clock.monotonic() + POLL_SECONDS
            elif line == "ok":
                if acknowledged:
                    raise RuntimeError("duplicate acknowledgement")
                acknowledged = True
            # If ok raced our status request, consume both replies before
            # sending the next line or asking whether the pen is parked.
            if acknowledged and not probing:
                return
        raise TimeoutError("missing command acknowledgement")

    def console(self):
        if not sys.stdin.isatty() or not select([sys.stdin], [], [], 0)[0]:
            return
        choice = input().strip().lower()
        if choice == "abort":
            raise KeyboardInterrupt
        if choice != "pause":
            return
        self.sock.sendall(b"!")
        self.wait_state("Hold:0", ("Run", "Idle", "Hold:1"))
        if input("Motion held. Enter to resume, anything else to abort: "):
            raise KeyboardInterrupt
        self.sock.sendall(b"~")

    def send(self, commands, interactive=False):
        for line in commands:
            if interactive:
                self.console()
            self.sock.sendall(line.encode("ascii") + b"\n")
            self.wait_ack()
        require_park(self.wait_state("Idle", ("Run",)))


def stream(address, jobs):
    with socket.create_connection((address, 23), timeout=15) as sock:
        device = Controller(sock)
        require_park(device.wait_state("Idle"))
        for layer, commands in jobs:
            try:
                input(
                    f"Fit pen {layer.number} ({layer.color}). Enter to plot, Ctrl-C to cancel. "
                )
            except (KeyboardInterrupt, EOFError):
                raise SystemExit("Cancelled before starting the layer.") from None
            require_park(device.wait_state("Idle"))
            print(
                "Type pause or abort and Enter between commands. Ctrl-C requests immediate hold."
            )
            try:
                device.send(commands, True)
            except KeyboardInterrupt:
                sock.sendall(b"!")
                try:
                    if (
                        input("Hold requested. Type RESET to discard the job: ")
                        == "RESET"
                    ):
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
