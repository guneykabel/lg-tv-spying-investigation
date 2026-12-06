#!/usr/bin/env python3
"""Run a command on the rooted LG TV over its Homebrew telnet root shell."""
import socket, sys, time

HOST = "172.20.10.3"
PORT = 23
IAC, DONT, WONT, DO, WILL = 255, 254, 252, 253, 251

def negotiate(sock, data, buf):
    """Refuse all telnet option requests, return payload bytes."""
    out = bytearray()
    i = 0
    data = buf + data
    while i < len(data):
        b = data[i]
        if b == IAC:
            if i + 2 >= len(data):
                return bytes(out), data[i:]
            cmd, opt = data[i+1], data[i+2]
            if cmd in (DO, DONT):
                sock.sendall(bytes([IAC, WONT, opt]))
            elif cmd in (WILL, WONT):
                sock.sendall(bytes([IAC, DONT, opt]))
            i += 3
        else:
            out.append(b)
            i += 1
    return bytes(out), b""

def run(cmd, timeout=25):
    marker = "__TVDONE__"
    s = socket.create_connection((HOST, PORT), timeout=10)
    s.settimeout(2.0)
    pending, text = b"", ""
    deadline = time.time() + 4
    while time.time() < deadline:
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            break
        if not chunk:
            break
        payload, pending = negotiate(s, chunk, pending)
        text += payload.decode("utf-8", "replace")
        if "#" in text or "$" in text:
            break
    s.sendall(("export PS1=; " + cmd + "; echo " + marker + "\n").encode())
    out, deadline = "", time.time() + timeout
    while time.time() < deadline:
        try:
            chunk = s.recv(4096)
        except socket.timeout:
            continue
        if not chunk:
            break
        payload, pending = negotiate(s, chunk, pending)
        out += payload.decode("utf-8", "replace")
        if marker in out.replace("echo " + marker, ""):
            break
    s.close()
    lines = [l.rstrip("\r") for l in out.split("\n")]
    lines = [l for l in lines if marker not in l and not l.startswith("export PS1=")]
    return "\n".join(lines).strip()

if __name__ == "__main__":
    print(run(" ".join(sys.argv[1:]) if len(sys.argv) > 1 else "id"))
