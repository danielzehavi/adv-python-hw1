"""Input file loading and validation for events and players."""

import json
import re
from pathlib import Path

from src.event import (
    CosmicTideEvent,
    Event,
    FoeEncounter,
    SolarEclipseEvent,
    SPECIAL_COSMIC_TIDE,
    SPECIAL_SOLAR_ECLIPSE,
)
from src.player import (
    Musketeer,
    PERSONALITY_RESPONSIBLE,
    PERSONALITY_RISK_TAKING,
    Pirate,
    Player,
    SKILL_MUSKETEER,
    SKILL_PIRATE,
    SKILL_VOODOO_MAGE,
    VoodooMage,
)

FOE_KEY = "Foe"
POWER_KEY = "Power"
DAMAGE_KEY = "Damage"
SPECIAL_KEY = "Special"

NAME_KEY = "Name"
SKILL_KEY = "Skill"
PERSONALITY_KEY = "Personality"

FOE_KEYS = {FOE_KEY, POWER_KEY, DAMAGE_KEY}
SPECIAL_KEYS = {SPECIAL_KEY}
PLAYER_KEYS = {NAME_KEY, SKILL_KEY, PERSONALITY_KEY}

VALID_FOE_TYPES = {
    "Privateer",
    "Mutineer",
    "Lord of the seas",
}
VALID_SPECIAL_EVENTS = {
    SPECIAL_SOLAR_ECLIPSE,
    SPECIAL_COSMIC_TIDE,
}
VALID_SKILLS = {
    SKILL_PIRATE,
    SKILL_MUSKETEER,
    SKILL_VOODOO_MAGE,
}
VALID_PERSONALITIES = {
    PERSONALITY_RESPONSIBLE,
    PERSONALITY_RISK_TAKING,
}

MIN_PLAYERS = 2
MAX_PLAYERS = 4
MIN_NAME_LENGTH = 3
MAX_NAME_LENGTH = 30
NAME_PATTERN = re.compile(r"^[a-z]+$")


def load_events(events_path: str | Path) -> list[Event]:
    """Load and validate events from a JSON file, returning Event instances."""
    raw_items = _load_json_list(events_path, "Invalid Events File")
    events: list[Event] = []
    has_foe_encounter = False

    for index, item in enumerate(raw_items):
        if not isinstance(item, dict):
            raise ValueError(
                f"Invalid Events File: item at index {index} must be an object"
            )
        event, is_foe = _parse_event_entry(item, index)
        events.append(event)
        if is_foe:
            has_foe_encounter = True

    if not has_foe_encounter:
        raise ValueError("Invalid Events File: must contain at least one foe encounter")
    return events


def load_players(players_path: str | Path) -> list[Player]:
    """Load and validate players from a JSON file, returning Player instances."""
    raw_items = _load_json_list(players_path, "Invalid Players File")
    if not (MIN_PLAYERS <= len(raw_items) <= MAX_PLAYERS):
        raise ValueError(
            f"Invalid Players File: expected {MIN_PLAYERS} to {MAX_PLAYERS} players"
        )

    players: list[Player] = []
    seen_names: set[str] = set()

    for index, item in enumerate(raw_items):
        if not isinstance(item, dict):
            raise ValueError(
                f"Invalid Players File: item at index {index} must be an object"
            )
        player = _parse_player_entry(item, index, seen_names)
        seen_names.add(player.get_name())
        players.append(player)

    return players


def _load_json_list(file_path: str | Path, error_prefix: str) -> list[object]:
    """Read a JSON file and verify that its top-level value is a list."""
    try:
        content = Path(file_path).read_text(encoding="utf-8")
        data = json.loads(content)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{error_prefix}: failed to read valid JSON") from exc

    if not isinstance(data, list):
        raise ValueError(f"{error_prefix}: top-level JSON value must be a list")
    return data


def _is_strict_positive_int(value: object) -> bool:
    """Return True only for positive integers (excluding booleans and floats)."""
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _parse_event_entry(entry: dict[str, object], index: int) -> tuple[Event, bool]:
    """Validate and construct a single foe or special event from a dict."""
    keys = set(entry.keys())
    if keys == FOE_KEYS:
        return _build_foe_encounter(entry, index), True
    if keys == SPECIAL_KEYS:
        return _build_special_event(entry, index), False
    raise ValueError(f"Invalid Events File: invalid keys at event index {index}")


def _build_foe_encounter(entry: dict[str, object], index: int) -> FoeEncounter:
    """Validate foe fields and construct a FoeEncounter."""
    foe_type = entry[FOE_KEY]
    power = entry[POWER_KEY]
    damage = entry[DAMAGE_KEY]

    if not isinstance(foe_type, str) or foe_type not in VALID_FOE_TYPES:
        raise ValueError(f"Invalid Events File: invalid foe type at index {index}")
    if not _is_strict_positive_int(power):
        raise ValueError(
            f"Invalid Events File: Power must be a positive integer at index {index}"
        )
    if not _is_strict_positive_int(damage):
        raise ValueError(
            f"Invalid Events File: Damage must be a positive integer at index {index}"
        )
    return FoeEncounter(foe_type=foe_type, combat_power=power, damage=damage)


def _build_special_event(entry: dict[str, object], index: int) -> Event:
    """Validate special event name and construct the corresponding Event."""
    special_name = entry[SPECIAL_KEY]
    if not isinstance(special_name, str) or special_name not in VALID_SPECIAL_EVENTS:
        raise ValueError(f"Invalid Events File: invalid special event at index {index}")
    if special_name == SPECIAL_SOLAR_ECLIPSE:
        return SolarEclipseEvent()
    return CosmicTideEvent()


def _parse_player_entry(
    entry: dict[str, object],
    index: int,
    seen_names: set[str],
) -> Player:
    """Validate player fields and construct the corresponding Player subclass."""
    if set(entry.keys()) != PLAYER_KEYS:
        raise ValueError(f"Invalid Players File: invalid keys at player index {index}")

    name = _validate_player_name(entry[NAME_KEY], seen_names, index)
    skill = entry[SKILL_KEY]
    personality = entry[PERSONALITY_KEY]

    if not isinstance(skill, str) or skill not in VALID_SKILLS:
        raise ValueError(f"Invalid Players File: invalid skill at player index {index}")
    if not isinstance(personality, str) or personality not in VALID_PERSONALITIES:
        raise ValueError(
            f"Invalid Players File: invalid personality at player index {index}"
        )
    if skill == SKILL_VOODOO_MAGE and personality != PERSONALITY_RESPONSIBLE:
        raise ValueError(
            f"Invalid Players File: Voodoo Mage must be Responsible at index {index}"
        )

    return _instantiate_player(name=name, skill=skill, personality=personality)


def _validate_player_name(name: object, seen_names: set[str], index: int) -> str:
    """Validate player name format, length bounds, and uniqueness."""
    if not isinstance(name, str):
        raise ValueError(
            f"Invalid Players File: Name must be a string at index {index}"
        )
    if not (MIN_NAME_LENGTH <= len(name) <= MAX_NAME_LENGTH):
        raise ValueError(
            f"Invalid Players File: Name length out of range at index {index}"
        )
    if not NAME_PATTERN.fullmatch(name):
        raise ValueError(
            f"Invalid Players File: invalid Name characters at index {index}"
        )
    if name in seen_names:
        raise ValueError(
            f"Invalid Players File: duplicate Name '{name}' at index {index}"
        )
    return name


def _instantiate_player(name: str, skill: str, personality: str) -> Player:
    """Create a concrete Player instance for the validated skill."""
    if skill == SKILL_PIRATE:
        return Pirate(name=name, personality=personality)
    if skill == SKILL_MUSKETEER:
        return Musketeer(name=name, personality=personality)
    return VoodooMage(name=name)
