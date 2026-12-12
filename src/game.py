"""The Game class - the entry point of your implementation.

Implement the game described in the assignment here. You may split your
code into more modules under src/ and import them from this file.
"""

from src import utilities


class Game:
    """Manages a full game: reads the input files and runs the rounds."""

    def __init__(self, events_path, players_path):
        """Read the events file and then the players file.

        Raise an exception with the message "Invalid Events File" or
        "Invalid Players File" if the matching file is invalid.
        """
        self.events_path = events_path
        self.players_path = players_path
        # TODO: read and validate the events file, then the players file

    def play(self):
        """Run the game from the opening message until the game is over."""
        # TODO: implement the game flow, printing only with the functions
        #       in the utilities module (for example utilities.print_barrier())
