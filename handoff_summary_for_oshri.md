# HW1 Handoff Summary

## What I Completed (Ready for Handoff)

* **Player model (`src/player.py`)**: Implemented the abstract `Player` base class (`ABC`) and the `Pirate`, `Musketeer`, and `VoodooMage` subclasses, including unrounded combat power calculation (`get_combat_power`) clamped at `0.0`, stat clamping (`Level` in `1..10`, `Force Points >= 0`, `Health Points` in `0..max_health`), close-range combat wear, and special-event effects.
* **Event logic (`src/event.py`)**: Implemented `Event` and concrete `FoeEncounter`, `SolarEclipseEvent`, and `CosmicTideEvent` classes, following the exact fight resolution order, computing actual HP/force deltas after clamping, and passing `player` objects to `src/utilities.py` message helpers.
* **Input loading and validation (`src/loaders.py`)**: Implemented `load_events` and `load_players` to validate JSON structure, exact case-sensitive keys, strict positive integers (excluding booleans and floats), minimum foe count, player count (`2..4`), lowercase English names (`3..30` chars) without duplicates, and `Voodoo Mage` + `Responsible` rules, raising exceptions containing `"Invalid Events File"` or `"Invalid Players File"`.
* **Conventions, docs, and unit tests**: Followed `code-writing-conventions.pdf` (casing, named constants, English docstrings, type hints, size/nesting limits) and verified 10 unit tests passing (`OK`) in `test/test_part1.py`.

---

## What Oshri Needs to Do Next

* **Place my modules under `src/`**: Add `player.py`, `event.py`, and `loaders.py` under `src/` without modifying `src/main.py` or `src/utilities.py`.
* **Implement `Game` (`src/game.py`) and the `Leaderboard`**:
  * In `__init__`, load and validate the events file first, then the players file.
  * In `play()`, print the opening message, run rounds and turns for alive players with cyclic event progression and accurate turn counting, check end conditions (alive at Level 10, all players knocked out, or 500 turns), print the end-of-round leaderboard sorted by `Alive`, `Level`, `Health Points`, and ascending lexicographical `Name`, and print the game-over and winner messages.
* **Use `src/utilities.py` only and follow coding conventions**: Do not call `print()` or `random` directly, and keep the new code aligned with `code-writing-conventions.pdf`.
* **Full-game run and submission package**: Run `python -m src.main` on `test/events.json` and `test/players.json` plus edge-case inputs together, then build the final `.zip` for Module:
  * src/ – the folder with all the .py files of your solution. Do not include generated files such as __pycache__/ folders or .pyc files.
  * submitters.json – a JSON file with the name and ID of each partner, located at the same
level as src/.
  * ai/ – copy into this folder all the prompts that you used with AI assistants to help you
implement the assignment. If you did not use any AI assistant, add to this folder a text
file named no_ai.txt that declares that you did not use an AI assistant.
  * You do not need to submit your own tests.