"""Unit tests for Player, Event, and input loaders (Part 1)."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.event import (
    CosmicTideEvent,
    FoeEncounter,
    SolarEclipseEvent,
)
from src.loaders import load_events, load_players
from src.player import Musketeer, Pirate, VoodooMage


class TestPlayerMechanics(unittest.TestCase):
    """Verify combat power formulas, bounds, and descriptions for players."""

    def test_initial_stats_and_describe(self) -> None:
        """Check starting values and exact describe() string formatting."""
        pirate = Pirate("jacksparrow", "RiskTaking")
        musketeer = Musketeer("athos", "Responsible")
        mage = VoodooMage("marie")

        self.assertEqual(pirate.get_health(), 120)
        self.assertEqual(musketeer.get_health(), 100)
        self.assertEqual(mage.get_personality(), "Responsible")
        self.assertEqual(
            pirate.describe(),
            "jacksparrow, Pirate, RiskTaking: "
            "Level 1, Force Points 5, Health Points 120",
        )

    def test_combat_power_formulas_and_luck_threshold(self) -> None:
        """Verify unrounded combat power and 0.1 randomness boundary."""
        pirate = Pirate("jack", "RiskTaking")
        self.assertAlmostEqual(
            pirate.get_combat_power(0.1),
            (5**1.3) + 1 + 5.0,
        )
        self.assertAlmostEqual(
            pirate.get_combat_power(0.0999),
            (5**1.3) + 1 - 5.0,
        )

        mage = VoodooMage("marie")
        self.assertAlmostEqual(
            mage.get_combat_power(0.5),
            2.0 * ((5**1.1) + 1) + 1.0,
        )
        self.assertAlmostEqual(
            mage.get_combat_power(0.05),
            0.5 * ((5**1.1) + 1) - 2.0,
        )

    def test_combat_power_never_negative_and_stat_bounds(self) -> None:
        """Ensure combat power, level, force, and health stay within bounds."""
        mage = VoodooMage("marie")
        mage.change_force(-100)
        self.assertEqual(mage.get_force(), 0)
        self.assertEqual(mage.get_combat_power(0.01), 0.0)

        mage.change_level(-5)
        self.assertEqual(mage.get_level(), 1)
        mage.change_level(50)
        self.assertEqual(mage.get_level(), 10)

        mage.change_health(50)
        self.assertEqual(mage.get_health(), 100)
        mage.change_health(-250)
        self.assertEqual(mage.get_health(), 0)
        self.assertFalse(mage.is_alive())


class TestEventExecution(unittest.TestCase):
    """Verify encounter resolution order, actual deltas, and special events."""

    def test_pirate_win_applies_close_range_wear_and_reward(self) -> None:
        """A surviving Pirate loses 3 HP from combat wear then gains 10 HP."""
        pirate = Pirate("jack", "RiskTaking")
        encounter = FoeEncounter("Privateer", combat_power=5, damage=5)

        with patch("src.event.utilities.get_rand", return_value=0.5) as mock_rand:
            outcome = encounter.execute(pirate)

        mock_rand.assert_called_once()
        self.assertEqual(outcome, "jack defeated the foe!")
        self.assertEqual(pirate.get_level(), 2)
        self.assertEqual(pirate.get_health(), 120)

    def test_pirate_dies_from_close_range_wear_despite_winning(self) -> None:
        """A Pirate winning with <= 3 HP dies and receives no level reward."""
        pirate = Pirate("jack", "RiskTaking")
        pirate.change_health(-117)
        encounter = FoeEncounter("Privateer", combat_power=1, damage=5)

        with patch("src.event.utilities.get_rand", return_value=0.5):
            outcome = encounter.execute(pirate)

        self.assertFalse(pirate.is_alive())
        self.assertEqual(pirate.get_health(), 0)
        self.assertEqual(pirate.get_level(), 1)
        self.assertEqual(
            outcome,
            "jack lost the fight and lost 3 Health Points",
        )

    def test_loss_caps_reported_damage_to_remaining_health(self) -> None:
        """Reported damage equals actual HP lost, not raw foe Damage."""
        musketeer = Musketeer("athos", "Responsible")
        musketeer.change_health(-80)
        encounter = FoeEncounter("Lord of the seas", combat_power=50, damage=35)

        with patch("src.event.utilities.get_rand", return_value=0.5):
            outcome = encounter.execute(musketeer)

        self.assertFalse(musketeer.is_alive())
        self.assertEqual(
            outcome,
            "athos lost the fight and lost 20 Health Points",
        )

    def test_special_events_report_actual_clamped_changes(self) -> None:
        """SolarEclipse and CosmicTide report clamped force and health deltas."""
        musketeer = Musketeer("athos", "Responsible")
        musketeer.change_force(-1)
        eclipse = SolarEclipseEvent()
        self.assertEqual(
            eclipse.execute(musketeer),
            "athos experienced a solar eclipse, Force Points changed by -4",
        )

        mage = VoodooMage("marie")
        tide = CosmicTideEvent()
        self.assertEqual(
            tide.execute(mage),
            "marie was swept by the cosmic tide, "
            "Force Points changed by -5, Health Points changed by -10",
        )


class TestInputLoaders(unittest.TestCase):
    """Verify valid sample files and error handling on malformed inputs."""

    def test_sample_files_load_successfully(self) -> None:
        """Load the provided sample events.json and players.json files."""
        events = load_events(Path("test/events.json"))
        players = load_players(Path("test/players.json"))

        self.assertEqual(len(events), 7)
        self.assertEqual(
            events[0].get_description(), "Privateer (Combat Power 5, Damage 5)"
        )
        self.assertEqual(events[1].get_description(), "SolarEclipse")
        self.assertEqual(len(players), 3)

    def test_invalid_events_file_cases(self) -> None:
        """Reject non-integer numbers, booleans, missing foes, and extra keys."""
        invalid_payloads = [
            [{"Special": "SolarEclipse"}],
            [{"Foe": "Privateer", "Power": True, "Damage": 5}],
            [{"Foe": "Privateer", "Power": 5.0, "Damage": 5}],
            [{"Foe": "Privateer", "Power": 5, "Damage": 5, "Extra": 1}],
            [{"foe": "Privateer", "Power": 5, "Damage": 5}],
        ]
        for payload in invalid_payloads:
            with self._temp_json(payload) as path:
                with self.assertRaisesRegex(ValueError, "Invalid Events File"):
                    load_events(path)

    def test_invalid_players_file_cases(self) -> None:
        """Reject bad counts, invalid names, duplicates, and RiskTaking mages."""
        invalid_payloads = [
            [{"Name": "onlyone", "Skill": "Pirate", "Personality": "RiskTaking"}],
            [
                {"Name": "ab", "Skill": "Pirate", "Personality": "RiskTaking"},
                {"Name": "athos", "Skill": "Musketeer", "Personality": "Responsible"},
            ],
            [
                {"Name": "Jack", "Skill": "Pirate", "Personality": "RiskTaking"},
                {"Name": "athos", "Skill": "Musketeer", "Personality": "Responsible"},
            ],
            [
                {"Name": "athos", "Skill": "Pirate", "Personality": "RiskTaking"},
                {"Name": "athos", "Skill": "Musketeer", "Personality": "Responsible"},
            ],
            [
                {"Name": "marie", "Skill": "Voodoo Mage", "Personality": "RiskTaking"},
                {"Name": "athos", "Skill": "Musketeer", "Personality": "Responsible"},
            ],
        ]
        for payload in invalid_payloads:
            with self._temp_json(payload) as path:
                with self.assertRaisesRegex(ValueError, "Invalid Players File"):
                    load_players(path)

    def _temp_json(self, payload: object):
        """Create a temporary JSON file path and clean it up afterward."""
        tmp = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            encoding="utf-8",
            delete=False,
        )
        json.dump(payload, tmp)
        tmp.close()
        path = Path(tmp.name)

        class _Cleanup:
            def __enter__(self_inner) -> Path:
                return path

            def __exit__(self_inner, *_args: object) -> None:
                path.unlink(missing_ok=True)

        return _Cleanup()


if __name__ == "__main__":
    unittest.main()
