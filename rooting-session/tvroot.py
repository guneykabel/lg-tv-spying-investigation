#!/usr/bin/env python3
"""Telnet-root runner. Usage: tvroot.py 'cmd' ['cmd' ...] -- [idle_seconds]"""
import socket
import sys
import time

HOST = "172.20.10.3"
PORT = 23
IAC = 255

args = sys.argv[1:]
idle = 2.0
if "--" in args:
    i = args.index("--")
    idle = float(args[i + 1])
    args = args[:i]

cmds = args
if not cmds:
    print("usage: tvroot.py 'command' ... [-- idle_secs]", file=sys.stderr)
    sys.exit(2)


def strip_iac(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    while i < len(data):
        if data[i] == IAC and i + 1 < len(data):
            cmd = data[i + 1]
            if cmd in (251, 252, 253, 254) and i + 2 < len(data):
                i += 3
                continue
            if cmd == 250:
                j = data.find(b"\xff\xf0", i)
                i = (j + 2) if j != -1 else len(data)
                continue
            i += 2
            continue
        out.append(data[i])
        i += 1
    return bytes(out)


s = socket.create_connection((HOST, PORT), timeout=8)
s.settimeout(0.3)
banner = b""
deadline = time.time() + 3
while time.time() < deadline:
    try:
        chunk = s.recv(4096)
    except socket.timeout:
        break
    if not chunk:
        break
    banner += chunk

payload = "".join("\n" + c + "\n" for c in cmds) + "\necho __TVROOT_END__\n"
s.sendall(payload.encode())

out = b""
end = time.time() + 45
last = time.time()
while time.time() < end:
    try:
        chunk = s.recv(65536)
    except socket.timeout:
        if time.time() - last > idle:
            break
        continue
    if not chunk:
        break
    out += chunk
    last = time.time()

s.close()
text = strip_iac(banner + out).decode("utf-8", "replace").replace("\r", "")
print(text)
