"""Player domain models, combat power calculations, and state updates."""

from abc import ABC, abstractmethod

MIN_LEVEL = 1
MAX_LEVEL = 10
INITIAL_LEVEL = 1
INITIAL_FORCE_POINTS = 5
DEFAULT_MAX_HEALTH = 100
PIRATE_MAX_HEALTH = 120
PIRATE_CLOSE_RANGE_DAMAGE = 3

LUCK_THRESHOLD = 0.1
RESPONSIBLE_WIN_BONUS = 1.0
RESPONSIBLE_LOSS_PENALTY = 2.0
RISK_TAKING_WIN_BONUS = 5.0
RISK_TAKING_LOSS_PENALTY = 5.0

PIRATE_FORCE_EXPONENT = 1.3
STANDARD_FORCE_EXPONENT = 1.1
VOODOO_SUCCESS_MULTIPLIER = 2.0
VOODOO_FAILURE_MULTIPLIER = 0.5

SKILL_PIRATE = "Pirate"
SKILL_MUSKETEER = "Musketeer"
SKILL_VOODOO_MAGE = "Voodoo Mage"

PERSONALITY_RESPONSIBLE = "Responsible"
PERSONALITY_RISK_TAKING = "RiskTaking"


class Player(ABC):
    """Abstract base class representing a player in the adventure game."""

    def __init__(
        self,
        name: str,
        skill: str,
        personality: str,
        max_health: int = DEFAULT_MAX_HEALTH,
    ) -> None:
        """Initialize a player with default starting level, force, and health."""
        self._name = name
        self._skill = skill
        self._personality = personality
        self._level = INITIAL_LEVEL
        self._force_points = INITIAL_FORCE_POINTS
        self._max_health = max_health
        self._health_points = max_health

    def get_name(self) -> str:
        """Return the player's name."""
        return self._name

    def get_level(self) -> int:
        """Return the player's current level."""
        return self._level

    def get_force(self) -> int:
        """Return the player's current force points."""
        return self._force_points

    def get_health(self) -> int:
        """Return the player's current health points."""
        return self._health_points

    def get_personality(self) -> str:
        """Return the player's personality trait."""
        return self._personality

    def is_alive(self) -> bool:
        """Return True if the player still has health points remaining."""
        return self._health_points > 0

    def get_combat_power(self, rand_value: float) -> float:
        """Compute total combat power using skill formula and personality roll."""
        is_lucky = rand_value >= LUCK_THRESHOLD
        base_power = self._compute_skill_power(is_lucky)
        adjusted_power = base_power + self._personality_adjustment(is_lucky)
        return max(0.0, adjusted_power)

    def change_health(self, delta: int) -> int:
        """Adjust health points within [0, max_health] and return actual change."""
        previous_health = self._health_points
        updated_health = previous_health + delta
        self._health_points = max(0, min(self._max_health, updated_health))
        return self._health_points - previous_health

    def change_force(self, delta: int) -> int:
        """Adjust force points without going below 0 and return actual change."""
        previous_force = self._force_points
        self._force_points = max(0, previous_force + delta)
        return self._force_points - previous_force

    def change_level(self, delta: int) -> None:
        """Adjust level within [MIN_LEVEL, MAX_LEVEL]."""
        updated_level = self._level + delta
        self._level = max(MIN_LEVEL, min(MAX_LEVEL, updated_level))

    def apply_combat_wear(self) -> None:
        """Apply post-fight close-range wear (none by default)."""

    def apply_solar_eclipse(self) -> int:
        """Apply SolarEclipse effect and return the actual force points change."""
        return self.change_force(self._solar_eclipse_force_delta())

    def apply_cosmic_tide(self) -> tuple[int, int]:
        """Apply CosmicTide effect and return (health_change, force_change)."""
        health_delta, force_delta = self._cosmic_tide_deltas()
        actual_health_change = self.change_health(health_delta)
        actual_force_change = self.change_force(force_delta)
        return actual_health_change, actual_force_change

    def describe(self) -> str:
        """Return the formatted player status string required by the spec."""
        return (
            f"{self._name}, {self._skill}, {self._personality}: "
            f"Level {self._level}, Force Points {self._force_points}, "
            f"Health Points {self._health_points}"
        )

    def _personality_adjustment(self, is_lucky: bool) -> float:
        """Return the combat power delta determined by player personality."""
        if self._personality == PERSONALITY_RISK_TAKING:
            return RISK_TAKING_WIN_BONUS if is_lucky else -RISK_TAKING_LOSS_PENALTY
        return RESPONSIBLE_WIN_BONUS if is_lucky else -RESPONSIBLE_LOSS_PENALTY

    @abstractmethod
    def _compute_skill_power(self, is_lucky: bool) -> float:
        """Compute base combat power from skill before personality adjustment."""

    @abstractmethod
    def _solar_eclipse_force_delta(self) -> int:
        """Return force points delta during a SolarEclipse event."""

    @abstractmethod
    def _cosmic_tide_deltas(self) -> tuple[int, int]:
        """Return (health_delta, force_delta) during a CosmicTide event."""


class Pirate(Player):
    """Close-range fighter with higher max health and post-fight wear."""

    def __init__(self, name: str, personality: str) -> None:
        """Initialize a Pirate with 120 starting and maximum health points."""
        super().__init__(name, SKILL_PIRATE, personality, max_health=PIRATE_MAX_HEALTH)

    def apply_combat_wear(self) -> None:
        """Deduct close-range combat health cost after every fight."""
        self.change_health(-PIRATE_CLOSE_RANGE_DAMAGE)

    def _compute_skill_power(self, is_lucky: bool) -> float:
        """Compute Pirate base combat power."""
        return (self._force_points**PIRATE_FORCE_EXPONENT) + self._level

    def _solar_eclipse_force_delta(self) -> int:
        """Return force points delta for a Pirate during SolarEclipse."""
        return -5

    def _cosmic_tide_deltas(self) -> tuple[int, int]:
        """Return (health_delta, force_delta) for a Pirate during CosmicTide."""
        return 0, 3


class Musketeer(Player):
    """Ranged fighter using muskets."""

    def __init__(self, name: str, personality: str) -> None:
        """Initialize a Musketeer with standard starting stats."""
        super().__init__(name, SKILL_MUSKETEER, personality)

    def _compute_skill_power(self, is_lucky: bool) -> float:
        """Compute Musketeer base combat power."""
        return (self._force_points**STANDARD_FORCE_EXPONENT) + self._level

    def _solar_eclipse_force_delta(self) -> int:
        """Return force points delta for a Musketeer during SolarEclipse."""
        return -10

    def _cosmic_tide_deltas(self) -> tuple[int, int]:
        """Return (health_delta, force_delta) for a Musketeer during CosmicTide."""
        return 0, 3


class VoodooMage(Player):
    """Spellcaster whose personality is always Responsible."""

    def __init__(self, name: str) -> None:
        """Initialize a Responsible Voodoo Mage."""
        super().__init__(name, SKILL_VOODOO_MAGE, PERSONALITY_RESPONSIBLE)

    def _compute_skill_power(self, is_lucky: bool) -> float:
        """Compute Voodoo Mage combat power based on spell success."""
        raw_power = (self._force_points**STANDARD_FORCE_EXPONENT) + self._level
        multiplier = (
            VOODOO_SUCCESS_MULTIPLIER if is_lucky else VOODOO_FAILURE_MULTIPLIER
        )
        return multiplier * raw_power

    def _solar_eclipse_force_delta(self) -> int:
        """Return force points delta for a Voodoo Mage during SolarEclipse."""
        return 10

    def _cosmic_tide_deltas(self) -> tuple[int, int]:
        """Return (health_delta, force_delta) for a Voodoo Mage during CosmicTide."""
        return -10, -5
