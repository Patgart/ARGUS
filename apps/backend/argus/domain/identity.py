# SPDX-License-Identifier: AGPL-3.0-only
"""Asset identifier normalisation and conservative correlation (ADR 0002).

Only *strong* identifiers (source record IDs, serial numbers, hardware or cloud instance IDs)
can link an observation to an existing asset. Weak identifiers (IP addresses, MAC addresses,
host names) are recorded as attributes but never merge assets: DHCP, NAT, overlapping ranges,
virtual MACs and cluster addresses make them ambiguous. IP addresses always carry a routing
domain namespace so identical addresses in different VRFs stay distinct.
"""

import ipaddress
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class IdentifierKind(StrEnum):
    SOURCE_RECORD = "source_record"
    SERIAL_NUMBER = "serial_number"
    HARDWARE_UUID = "hardware_uuid"
    CLOUD_INSTANCE = "cloud_instance"
    MAC = "mac"
    IP = "ip"
    FQDN = "fqdn"
    HOSTNAME = "hostname"


STRONG = frozenset(
    {
        IdentifierKind.SOURCE_RECORD,
        IdentifierKind.SERIAL_NUMBER,
        IdentifierKind.HARDWARE_UUID,
        IdentifierKind.CLOUD_INSTANCE,
    }
)
# Namespace that scopes the value: the source instance for record IDs, the vendor for serial
# numbers, the cloud account for instances and the routing domain (VRF) for IP addresses.
NAMESPACED = frozenset(
    {
        IdentifierKind.SOURCE_RECORD,
        IdentifierKind.SERIAL_NUMBER,
        IdentifierKind.CLOUD_INSTANCE,
        IdentifierKind.IP,
    }
)
_HOST = re.compile(
    r"^(?=.{1,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)*$"
)


@dataclass(frozen=True)
class Identifier:
    kind: IdentifierKind
    value: str
    namespace: str = ""

    @property
    def strong(self) -> bool:
        return self.kind in STRONG


def normalise(kind: IdentifierKind, value: str, namespace: str = "") -> Identifier:
    raw = value.strip()
    namespace = namespace.strip().lower()
    if not raw:
        raise ValueError("Identifier value is empty")
    if kind in NAMESPACED and not namespace:
        raise ValueError(f"{kind} identifiers require a namespace")
    if kind not in NAMESPACED and namespace:
        raise ValueError(f"{kind} identifiers do not take a namespace")
    if kind is IdentifierKind.IP:
        normalised = str(ipaddress.ip_address(raw))
    elif kind is IdentifierKind.MAC:
        digits = re.sub(r"[^0-9a-f]", "", raw.lower())
        if len(digits) != 12:
            raise ValueError("MAC address must have 12 hexadecimal digits")
        normalised = ":".join(digits[i : i + 2] for i in range(0, 12, 2))
    elif kind is IdentifierKind.HARDWARE_UUID:
        normalised = str(UUID(raw))
    elif kind in (IdentifierKind.FQDN, IdentifierKind.HOSTNAME):
        normalised = raw.lower().rstrip(".")
        if not _HOST.fullmatch(normalised):
            raise ValueError("Invalid host name")
    elif kind is IdentifierKind.SERIAL_NUMBER:
        normalised = raw.upper()
    else:
        normalised = raw
    return Identifier(kind, normalised, namespace)


@dataclass(frozen=True)
class Match:
    asset_id: UUID | None
    conflict: tuple[UUID, ...] = ()
    reason: str = ""


def correlate(known: Mapping[UUID, Iterable[Identifier]], incoming: Iterable[Identifier]) -> Match:
    """Find the existing asset for an observation using strong identifiers only.

    Returns ``asset_id=None`` without conflict for a new asset, and ``asset_id=None`` with the
    conflicting asset IDs when strong identifiers point to more than one asset. Conflicts are
    never merged automatically.
    """
    strong = {identifier for identifier in incoming if identifier.strong}
    if not strong:
        return Match(None, reason="no strong identifier: new asset")
    hits = sorted(
        {asset for asset, identifiers in known.items() if strong & set(identifiers)}, key=str
    )
    if len(hits) == 1:
        return Match(hits[0], reason="strong identifier match")
    if hits:
        return Match(None, tuple(hits), "strong identifiers match several assets")
    return Match(None, reason="no strong identifier match: new asset")
