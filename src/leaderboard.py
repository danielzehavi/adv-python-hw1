"""Leaderboard ranking and printing."""

from src import utilities
from src.player import Player


def rank_players(players: list[Player]) -> list[Player]:
    """Return the players sorted by the leaderboard rules.

    Living players come first, then higher Level, then more Health Points,
    then name in ascending lexicographic order.
    """
    return sorted(players, key=_ranking_key)


def print_leaderboard(players: list[Player]) -> None:
    """Print the leaderboard header, every ranked player, and a barrier."""
    utilities.print_leaderboard_message()
    for rank, player in enumerate(rank_players(players), start=1):
        utilities.print_leaderboard_entry(rank, player)
    utilities.print_barrier()


def _ranking_key(player: Player) -> tuple[bool, int, int, str]:
    """Return a sort key that places better-ranked players first."""
    return (
        not player.is_alive(),
        -player.get_level(),
        -player.get_health(),
        player.get_name(),
    )
