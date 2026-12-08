# SPDX-License-Identifier: AGPL-3.0-only
from uuid import uuid4

import pytest

from argus.domain.identity import Identifier, IdentifierKind, correlate, normalise

K = IdentifierKind


def test_normalisation() -> None:
    assert normalise(K.MAC, "00-1A-2B-3C-4D-5E").value == "00:1a:2b:3c:4d:5e"
    assert normalise(K.IP, "2001:DB8::0001", "vrf-prod").value == "2001:db8::1"
    assert normalise(K.FQDN, "Web01.Corp.Example.").value == "web01.corp.example"
    assert normalise(K.SERIAL_NUMBER, " fgt60f123 ", "fortinet").value == "FGT60F123"
    with pytest.raises(ValueError, match="namespace"):
        normalise(K.IP, "10.0.0.1")
    with pytest.raises(ValueError):
        normalise(K.MAC, "00:1a")
    with pytest.raises(ValueError):
        normalise(K.HOSTNAME, "bad host")


def test_same_ip_never_merges_assets() -> None:
    first, second = uuid4(), uuid4()
    ip = normalise(K.IP, "10.0.0.5", "vrf-a")
    known = {first: {ip, normalise(K.HOSTNAME, "printer")}}
    match = correlate(known, {ip, normalise(K.HOSTNAME, "printer")})
    assert match.asset_id is None and match.conflict == ()
    assert second not in known


def test_same_ip_in_other_routing_domain_is_distinct() -> None:
    assert normalise(K.IP, "10.0.0.5", "vrf-a") != normalise(K.IP, "10.0.0.5", "vrf-b")


def test_strong_identifier_matches_one_asset() -> None:
    asset = uuid4()
    record = normalise(K.SOURCE_RECORD, "device/42", "netbox-prod")
    known = {asset: {record}, uuid4(): {normalise(K.SOURCE_RECORD, "device/43", "netbox-prod")}}
    assert correlate(known, {record, normalise(K.IP, "10.0.0.5", "vrf-a")}).asset_id == asset


def test_source_record_is_scoped_to_its_source_instance() -> None:
    asset = uuid4()
    known = {asset: {normalise(K.SOURCE_RECORD, "42", "netbox-prod")}}
    assert correlate(known, {normalise(K.SOURCE_RECORD, "42", "crowdstrike-eu")}).asset_id is None


def test_conflicting_strong_identifiers_are_not_merged() -> None:
    a, b = uuid4(), uuid4()
    serial = normalise(K.SERIAL_NUMBER, "ABC", "vendor")
    record = normalise(K.SOURCE_RECORD, "vm-1", "vcenter")
    match = correlate({a: {serial}, b: {record}}, {serial, record})
    assert match.asset_id is None
    assert set(match.conflict) == {a, b}


def test_identifier_strength() -> None:
    assert Identifier(K.SERIAL_NUMBER, "X", "v").strong
    assert not Identifier(K.MAC, "00:00:00:00:00:01").strong
