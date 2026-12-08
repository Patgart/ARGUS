# SPDX-License-Identifier: AGPL-3.0-only
"""Outbound connection policy (ADR 0003).

Every outbound request to an administrator- or user-configured endpoint must be checked with
``resolve_destination`` and then connect only to the returned addresses with redirects disabled.
The policy denies internal, loopback, link-local and cloud metadata destinations by default, so a
connector, AI provider or identity setting cannot be turned into server-side request forgery.
"""

import ipaddress
import socket
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from urllib.parse import urlsplit

IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address
IPNetwork = ipaddress.IPv4Network | ipaddress.IPv6Network
Resolver = Callable[[str, int], Iterable[str]]

# Destinations that are never reachable, even when an administrator allows a covering range.
ALWAYS_DENIED: tuple[IPNetwork, ...] = tuple(
    ipaddress.ip_network(network)
    for network in (
        "0.0.0.0/8",  # "this network"
        "169.254.169.254/32",  # AWS, Azure, GCP, OpenStack instance metadata
        "169.254.170.2/32",  # AWS ECS task metadata
        "168.63.129.16/32",  # Azure WireServer
        "100.100.100.200/32",  # Alibaba Cloud metadata
        "224.0.0.0/4",  # multicast
        "255.255.255.255/32",
        "::/128",
        "fd00:ec2::254/128",  # AWS IPv6 metadata
        "ff00::/8",  # multicast
    )
)
DEFAULT_PORTS = {"https": 443, "http": 80}
NAT64 = ipaddress.ip_network("64:ff9b::/96")


class EgressDeniedError(ValueError):
    """The destination is not permitted by the outbound connection policy."""


@dataclass(frozen=True)
class EgressPolicy:
    """Outbound policy. Public destinations are allowed; everything internal needs an allow entry.

    ``allow_networks`` admits internal ranges such as an on-premises identity provider or
    firewall management network. ``deny_networks`` blocks additional ranges and wins over allow.
    """

    schemes: frozenset[str] = frozenset({"https"})
    ports: frozenset[int] = frozenset({443})
    allow_networks: tuple[IPNetwork, ...] = ()
    deny_networks: tuple[IPNetwork, ...] = ()

    @classmethod
    def from_strings(
        cls,
        allow: Iterable[str] = (),
        deny: Iterable[str] = (),
        *,
        schemes: Iterable[str] = ("https",),
        ports: Iterable[int] = (443,),
    ) -> "EgressPolicy":
        return cls(
            schemes=frozenset(scheme.lower() for scheme in schemes),
            ports=frozenset(ports),
            allow_networks=tuple(ipaddress.ip_network(value, strict=True) for value in allow),
            deny_networks=tuple(ipaddress.ip_network(value, strict=True) for value in deny),
        )

    def check_address(self, address: IPAddress) -> None:
        address = _canonical(address)
        if any(address in network for network in ALWAYS_DENIED):
            raise EgressDeniedError(f"Destination {address} is never permitted")
        if any(address in network for network in self.deny_networks):
            raise EgressDeniedError(f"Destination {address} is denied by policy")
        if address.is_global and not address.is_multicast:
            return
        if any(address in network for network in self.allow_networks):
            return
        raise EgressDeniedError(f"Internal destination {address} requires an explicit allow entry")


@dataclass(frozen=True)
class Destination:
    url: str
    scheme: str
    host: str
    port: int
    addresses: tuple[IPAddress, ...] = field(default_factory=tuple)


def _canonical(address: IPAddress) -> IPAddress:
    """Evaluate IPv4 embedded in IPv6 forms as the IPv4 address it reaches."""
    if isinstance(address, ipaddress.IPv6Address):
        if address.ipv4_mapped is not None:
            return address.ipv4_mapped
        if address in NAT64:
            return ipaddress.IPv4Address(int(address) & 0xFFFFFFFF)
    return address


def system_resolver(host: str, port: int) -> list[str]:
    results = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return [str(info[4][0]) for info in results]


def resolve_destination(
    url: str, policy: EgressPolicy, resolver: Resolver = system_resolver
) -> Destination:
    """Validate ``url`` and every address its host resolves to.

    Callers must connect to one of ``Destination.addresses`` (pinning) and must not follow
    redirects, otherwise DNS rebinding or a redirect can bypass the check.
    """
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as error:
        raise EgressDeniedError("Malformed URL") from error
    scheme = parts.scheme.lower()
    if scheme not in policy.schemes:
        raise EgressDeniedError(f"Scheme {scheme or '(none)'} is not permitted")
    if parts.username is not None or parts.password is not None:
        raise EgressDeniedError("Credentials in URLs are not permitted")
    host = parts.hostname
    if not host:
        raise EgressDeniedError("URL has no host")
    port = port or DEFAULT_PORTS.get(scheme)
    if port is None or port not in policy.ports:
        raise EgressDeniedError(f"Port {port} is not permitted")
    try:
        literal: IPAddress | None = ipaddress.ip_address(host)
    except ValueError:
        literal = None
    if literal is not None:
        addresses: tuple[IPAddress, ...] = (literal,)
    else:
        try:
            ascii_host = host.encode("idna").decode("ascii")
        except UnicodeError as error:
            raise EgressDeniedError("Invalid host name") from error
        try:
            resolved = resolver(ascii_host, port)
            addresses = tuple(dict.fromkeys(ipaddress.ip_address(a) for a in resolved))
        except (OSError, ValueError) as error:
            raise EgressDeniedError(f"Host {ascii_host} could not be resolved") from error
        if not addresses:
            raise EgressDeniedError(f"Host {ascii_host} has no addresses")
    for address in addresses:
        policy.check_address(address)
    return Destination(url=url, scheme=scheme, host=host, port=port, addresses=addresses)
