import tomllib
from pathlib import Path

from internship_agent.profile import is_filled_in

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str) -> dict[str, str]:
    return tomllib.loads((ROOT / name).read_text(encoding="utf-8"))


def test_unedited_example_cannot_send() -> None:
    assert not is_filled_in(_load("profile.example.toml"))
    assert not is_filled_in({})


def test_real_profile_can_send() -> None:
    assert is_filled_in(_load("tests/profile.toml"))
