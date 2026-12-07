#!/usr/bin/env python3
"""Lets the side panel start and stop the mock tool server. Standard library only.

The browser starts this script (a "native messaging host") when the panel asks, with one request, and it ends after
the answer. Install it once with:  python3 shared/install_launcher.py

It can do one thing: run shared/mock_tools.py of this project on 127.0.0.1, for one step and one port.
Requests, as JSON:  {"cmd": "start", "test": "UI-10.1", "port": 8900}   {"cmd": "stop", "port": 8900}   {"cmd": "status", "port": 8900}
"""
import json
import os
import re
import signal
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "shared" / "mock_tools.py"


def read():
    size = sys.stdin.buffer.read(4)
    return json.loads(sys.stdin.buffer.read(struct.unpack("=I", size)[0])) if len(size) == 4 else None


def write(message):
    data = json.dumps(message).encode()
    sys.stdout.buffer.write(struct.pack("=I", len(data)) + data)
    sys.stdout.buffer.flush()


def record(port):
    """Where the process of a port is written down, so that a later request can stop it."""
    return Path(tempfile.gettempdir()) / f"assistant-eval-mock-server-{port}.json"


def answers(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/status", timeout=1) as r:
            return json.load(r)
    except (OSError, ValueError):
        return None


def stop(port):
    """Stop the server that this launcher started on the port. Returns whether there was one."""
    path = record(port)
    if not path.exists():
        return False
    pid = json.loads(path.read_text())["pid"]
    path.unlink()
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        return False                      # it had ended already
    for _ in range(40):
        if answers(port) is None:
            break
        time.sleep(0.1)
    return True


def start(test, port):
    stop(port)
    if answers(port) is not None:
        raise ValueError(f"a mock server that the panel did not start is running on port {port}. Stop it in its terminal first")
    detached = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    with open(os.devnull, "r+b") as null:
        process = subprocess.Popen([sys.executable, str(SERVER), "--test", test, "--port", str(port)], cwd=ROOT, stdin=null, stdout=null, stderr=null, close_fds=True, **detached)
    record(port).write_text(json.dumps({"pid": process.pid, "test": test}))
    for _ in range(50):
        if answers(port) is not None:
            return process.pid
        if process.poll() is not None:
            break
        time.sleep(0.1)
    stop(port)
    raise ValueError(f"the mock server did not start on port {port}. Try it in a terminal: python3 shared/mock_tools.py --test {test} --port {port}")


def handle(m):
    cmd, port = m.get("cmd"), m.get("port", 8900)
    if not isinstance(port, int) or isinstance(port, bool) or not 1024 <= port <= 65535:
        raise ValueError("the port must be a number from 1024 to 65535")
    if cmd == "start":
        test = m.get("test")
        if not isinstance(test, str) or not re.fullmatch(r"(UI|API)-\d\d\.\d", test):
            raise ValueError("the step must look like UI-10.1")
        return {"ok": True, "pid": start(test, port), "test": test}
    if cmd == "stop":
        return {"ok": True, "stopped": stop(port)}
    if cmd == "status":
        return {"ok": True, "started_here": record(port).exists(), "running": answers(port) is not None, "root": str(ROOT)}
    raise ValueError("unknown request")


def main():
    message = read()
    if message is None:
        sys.exit("This script is started by the browser. Install it with: python3 shared/install_launcher.py")
    try:
        write(handle(message))
    except Exception as e:                # the panel shows the reason
        write({"ok": False, "error": str(e)})


if __name__ == "__main__":
    main()
