"""Limit an isolated browser to HTTPS tunnels to configured publisher hosts."""

import argparse
import ipaddress
import re
import socket
from urllib.parse import urlsplit

from proxy_relay import Relay, Server

LOCAL_PORT = 18776
MAX_HEADERS = 8192
DOMAIN = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+\Z")
CONNECT = re.compile(rb"CONNECT ([A-Za-z0-9.-]+):443 HTTP/1\.[01]\r\n")


def upstream_address(value):
    url = urlsplit(value)
    if (url.scheme != "http" or not url.hostname or url.username is not None
            or url.path not in {"", "/"} or url.query or url.fragment or not url.port):
        raise ValueError("Browser proxy requires an HTTP origin with an explicit port")
    return socket.gethostbyname(url.hostname), url.port


class BrowserRelay(Relay):
    def initial_request(self):
        data = bytearray()
        while b"\r\n\r\n" not in data and len(data) < MAX_HEADERS:
            chunk = self.request.recv(MAX_HEADERS - len(data))
            if not chunk:
                return b""
            data.extend(chunk)
        match = CONNECT.match(data) if b"\r\n\r\n" in data else None
        target = match[1].decode("ascii").casefold() if match else ""
        if target not in self.server.allowed_hosts:
            self.request.sendall(b"HTTP/1.1 403 Forbidden\r\nConnection: close\r\nContent-Length: 0\r\n\r\n")
            return b""
        authority = target.encode("ascii") + b":443"
        return b"CONNECT " + authority + b" HTTP/1.1\r\nHost: " + authority + b"\r\n\r\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--address-of")
    parser.add_argument("--upstream-ip", type=ipaddress.IPv4Address)
    parser.add_argument("--upstream-port", type=int)
    parser.add_argument("--hosts", default="")
    args = parser.parse_args()
    if args.address_of:
        print(*upstream_address(args.address_of))
        return
    hosts = {host.casefold().strip() for host in args.hosts.split(",")}
    if not all(DOMAIN.fullmatch(host) for host in hosts) or not args.upstream_ip or not args.upstream_port:
        parser.error("Set an upstream endpoint and exact HTTPS host names")
    with Server(("127.0.0.1", LOCAL_PORT), BrowserRelay) as server:
        server.upstream = (str(args.upstream_ip), args.upstream_port)
        server.allowed_hosts = hosts
        server.serve_forever()


if __name__ == "__main__":
    main()
