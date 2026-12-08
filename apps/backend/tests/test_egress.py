# SPDX-License-Identifier: AGPL-3.0-only
import pytest

from argus.egress import EgressDeniedError, EgressPolicy, resolve_destination


def resolver(table: dict[str, list[str]]):  # type: ignore[no-untyped-def]
    def resolve(host: str, port: int) -> list[str]:
        if host not in table:
            raise OSError("synthetic NXDOMAIN")
        return table[host]

    return resolve


PUBLIC = resolver({"public.example.test": ["8.8.8.8"]})
DEFAULT = EgressPolicy()


def test_public_https_destination_is_allowed_and_pinned() -> None:
    destination = resolve_destination("https://public.example.test/keys", DEFAULT, PUBLIC)
    assert [str(a) for a in destination.addresses] == ["8.8.8.8"]
    assert destination.port == 443


@pytest.mark.parametrize(
    "url",
    [
        "https://127.0.0.1/",
        "https://localhost.example.test/",
        "https://10.1.2.3/",
        "https://172.16.0.1/",
        "https://192.168.1.1/",
        "https://100.64.0.1/",
        "https://169.254.169.254/latest/meta-data/",
        "https://[::1]/",
        "https://[fd12:3456::1]/",
        "https://[fe80::1]/",
        "https://[::ffff:127.0.0.1]/",
        "https://[::ffff:169.254.169.254]/",
        "https://[64:ff9b::a9fe:a9fe]/",
        "https://0.0.0.0/",
        "https://2130706433/",
        "https://0x7f.1/",
        "https://rebind.example.test/",
    ],
)
def test_internal_destinations_are_denied_by_default(url: str) -> None:
    table = {
        "localhost.example.test": ["127.0.0.1"],
        "rebind.example.test": ["8.8.8.8", "10.0.0.5"],
    }
    with pytest.raises(EgressDeniedError):
        resolve_destination(url, DEFAULT, resolver(table))


@pytest.mark.parametrize(
    "url",
    [
        "http://public.example.test/",
        "ftp://public.example.test/",
        "file:///etc/passwd",
        "gopher://public.example.test/",
        "https://user:secret@public.example.test/",
        "https://public.example.test:8443/",
        "https:///nohost",
        "https://public.example.test:99999/",
        "https://missing.example.test/",
    ],
)
def test_scheme_port_userinfo_and_resolution_are_enforced(url: str) -> None:
    with pytest.raises(EgressDeniedError):
        resolve_destination(url, DEFAULT, PUBLIC)


def test_explicit_allow_admits_internal_range() -> None:
    policy = EgressPolicy.from_strings(allow=["10.20.0.0/16"])
    internal = resolver({"keycloak.corp.test": ["10.20.1.5"]})
    destination = resolve_destination("https://keycloak.corp.test/certs", policy, internal)
    assert str(destination.addresses[0]) == "10.20.1.5"
    with pytest.raises(EgressDeniedError):
        resolve_destination("https://10.21.0.1/", policy, internal)


def test_metadata_is_denied_even_when_allowed() -> None:
    policy = EgressPolicy.from_strings(allow=["169.254.0.0/16", "0.0.0.0/0"])
    with pytest.raises(EgressDeniedError, match="never permitted"):
        resolve_destination("https://169.254.169.254/", policy, PUBLIC)


def test_deny_wins_over_public_and_allow() -> None:
    policy = EgressPolicy.from_strings(allow=["10.0.0.0/8"], deny=["8.8.8.0/24", "10.9.0.0/16"])
    with pytest.raises(EgressDeniedError, match="denied by policy"):
        resolve_destination("https://public.example.test/", policy, PUBLIC)
    with pytest.raises(EgressDeniedError, match="denied by policy"):
        resolve_destination("https://10.9.0.1/", policy, PUBLIC)


def test_custom_schemes_and_ports() -> None:
    policy = EgressPolicy.from_strings(schemes=["https", "http"], ports=[443, 8443])
    assert resolve_destination("https://public.example.test:8443/", policy, PUBLIC).port == 8443
    with pytest.raises(EgressDeniedError):
        resolve_destination("http://public.example.test/", policy, PUBLIC)
