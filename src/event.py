"""Game events: foe encounters and special cosmic events."""

from abc import ABC, abstractmethod

from src import utilities
from src.player import Player

WIN_HEALTH_REWARD = 10
WIN_LEVEL_DELTA = 1
LOSS_LEVEL_DELTA = -1

SPECIAL_SOLAR_ECLIPSE = "SolarEclipse"
SPECIAL_COSMIC_TIDE = "CosmicTide"


class Event(ABC):
    """Abstract base class representing a turn event in the game."""

    @abstractmethod
    def get_description(self) -> str:
        """Return the formatted event description required by the spec."""

    @abstractmethod
    def execute(self, player: Player) -> str:
        """Apply this event to the given player and return the outcome message."""


class FoeEncounter(Event):
    """Combat encounter between a player and a foe."""

    def __init__(self, foe_type: str, combat_power: int, damage: int) -> None:
        """Initialize a foe encounter with its type, power, and damage."""
        self._foe_type = foe_type
        self._combat_power = combat_power
        self._damage = damage

    def get_description(self) -> str:
        """Return '<Foe Type> (Combat Power <Power>, Damage <Damage>)'."""
        return (
            f"{self._foe_type} "
            f"(Combat Power {self._combat_power}, Damage {self._damage})"
        )

    def execute(self, player: Player) -> str:
        """Resolve combat in exact spec order and return the outcome message."""
        health_before = player.get_health()
        rand_value = utilities.get_rand()
        player_won = player.get_combat_power(rand_value) > self._combat_power

        if not player_won:
            player.change_health(-self._damage)
        player.apply_combat_wear()

        if player.is_alive():
            self._apply_living_outcome(player, player_won)

        actual_damage = health_before - player.get_health()
        return self._build_outcome_message(player, player_won, actual_damage)

    def _apply_living_outcome(self, player: Player, player_won: bool) -> None:
        """Update level and health reward only if the player survived the fight."""
        if player_won:
            player.change_level(WIN_LEVEL_DELTA)
            player.change_health(WIN_HEALTH_REWARD)
            return
        player.change_level(LOSS_LEVEL_DELTA)

    def _build_outcome_message(
        self,
        player: Player,
        player_won: bool,
        actual_damage: int,
    ) -> str:
        """Build the exact utility message for combat win or loss/death."""
        if player_won and player.is_alive():
            return utilities.get_encounter_won_message(player)
        return utilities.get_encounter_lost_message(player, actual_damage)


class SolarEclipseEvent(Event):
    """Special event modifying force points according to player skill."""

    def get_description(self) -> str:
        """Return the exact special event name."""
        return SPECIAL_SOLAR_ECLIPSE

    def execute(self, player: Player) -> str:
        """Apply SolarEclipse to the player and return the formatted message."""
        actual_force_change = player.apply_solar_eclipse()
        return utilities.get_solar_eclipse_message(player, actual_force_change)


class CosmicTideEvent(Event):
    """Special event modifying health and force points according to player skill."""

    def get_description(self) -> str:
        """Return the exact special event name."""
        return SPECIAL_COSMIC_TIDE

    def execute(self, player: Player) -> str:
        """Apply CosmicTide to the player and return the formatted message."""
        actual_health_change, actual_force_change = player.apply_cosmic_tide()
        return utilities.get_cosmic_tide_message(
            player,
            actual_force_change,
            actual_health_change,
        )
