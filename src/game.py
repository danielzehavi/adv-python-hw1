"""The Game class - reads the input files and runs the game until it ends."""

from itertools import cycle

from src import utilities
from src.event import Event
from src.leaderboard import print_leaderboard, rank_players
from src.loaders import load_events, load_players
from src.player import MAX_LEVEL, Player

MAX_TURNS = 500


class Game:
    """Manages a full game: reads the input files and runs the rounds."""

    def __init__(self, events_path, players_path):
        """Read the events file and then the players file.

        Raise an exception with the message "Invalid Events File" or
        "Invalid Players File" if the matching file is invalid.
        """
        self._events: list[Event] = load_events(events_path)
        self._players: list[Player] = load_players(players_path)
        self._next_events = cycle(self._events)
        self._turn_number = 0
        self._winner: Player | None = None

    def play(self):
        """Run the game from the opening message until the game is over."""
        self._print_opening()
        round_number = 0
        while self._winner is None:
            round_number += 1
            self._play_round(round_number)
        utilities.print_game_over()
        utilities.print_winner(self._winner)

    def _print_opening(self) -> None:
        """Print the opening message with all the players in playing order."""
        utilities.print_start_message()
        for index, player in enumerate(self._players, start=1):
            utilities.print_start_player_entry(index, player)
        utilities.print_barrier()

    def _play_round(self, round_number: int) -> None:
        """Play one turn for every living player, then print the leaderboard."""
        utilities.print_round_start(round_number)
        for player in self._players:
            if not player.is_alive():
                continue
            self._play_turn(player)
            if self._winner is not None:
                break
        utilities.print_round_end()
        print_leaderboard(self._players)

    def _play_turn(self, player: Player) -> None:
        """Let the player experience the next event, then check for game end."""
        self._turn_number += 1
        event = next(self._next_events)
        utilities.print_turn_details(self._turn_number, player, event)
        utilities.print_turn_outcome(event.execute(player))
        self._winner = self._find_winner(player)

    def _find_winner(self, current_player: Player) -> Player | None:
        """Return the winner if the game ended after this turn, otherwise None."""
        if current_player.is_alive() and current_player.get_level() == MAX_LEVEL:
            return current_player
        if self._is_everyone_knocked_out() or self._turn_number >= MAX_TURNS:
            return rank_players(self._players)[0]
        return None

    def _is_everyone_knocked_out(self) -> bool:
        """Return True if no player is still alive."""
        return not any(player.is_alive() for player in self._players)
