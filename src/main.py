"""Entry point of HW1 - DO NOT MODIFY THIS FILE.

Usage (from the root folder of the project):
    uv run python -m src.main <events_file> <players_file>
"""

import sys
import traceback

from src import utilities  # noqa: F401 - sets the random seed before the game starts
from src.game import Game


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python -m src.main <events_file> <players_file>")

    events_path, players_path = sys.argv[1], sys.argv[2]
    try:
        game = Game(events_path, players_path)
        game.play()
    except Exception as error:
        print(error)
        traceback.print_exc()  # to stderr - helps you debug, not checked


if __name__ == "__main__":
    main()
