"""Output and randomness utilities for HW1 - DO NOT MODIFY THIS FILE.

Your program's output is checked automatically, line by line, so all
output must be printed using the functions in this module. Do not call
print() yourselves.

All randomness in the game must come from get_rand(). Do not use the
random module directly and do not set a seed - the seed is set here by
the grading harness, which makes every run of the game reproducible.

In the functions below, `player` is an object of your Player class and
`event` is an object of your Event class (see section 4.1 of the
assignment).
"""

import random

SEED = 2026  # set by the grading harness

_rng = random.Random(SEED)

BARRIER_WIDTH = 40


def get_rand():
    """Return a random float in the range [0.0, 1.0).

    This is the only way to get a random number in the game. Call it
    exactly once in every encounter with a foe.
    """
    return _rng.random()


def print_barrier():
    """Print a separating line."""
    print("-" * BARRIER_WIDTH)


def print_start_message():
    """Print the opening message of the game (before the player list)."""
    print("Ahoy! A new adventure begins.")
    print("The players are:")


def print_start_player_entry(index, player):
    """Print one player in the opening message.

    index -- the player's position in the players file, starting from 1.
    """
    print(f"{index}. {player.describe()}")


def print_round_start(round_number):
    """Print the start-of-round message.

    round_number -- the number of the round, starting from 1.
    """
    print(f"Round {round_number}")


def print_round_end():
    """Print the end-of-round message (after all the turns of the round)."""
    print("End of round")


def print_turn_details(turn_number, player, event):
    """Print the details of a turn, before the turn is played.

    turn_number -- the number of the turn since the start of the game,
                   starting from 1.
    """
    print(f"Turn {turn_number}: {player.get_name()} encounters "
          f"{event.get_description()}")


def print_turn_outcome(outcome):
    """Print the outcome of a turn, after the turn is played.

    outcome -- a message returned by one of the get_..._message functions.
    """
    print(outcome)


def get_encounter_won_message(player):
    """Return the outcome message for a player that defeated a foe."""
    return f"{player.get_name()} defeated the foe!"


def get_encounter_lost_message(player, damage):
    """Return the outcome message for a player that lost to a foe.

    damage -- the number of Health Points the player actually lost in
              the fight, calculated after the fight:
              Health Points before the fight - Health Points after the fight.
              (It includes a Pirate's close-range damage, and is never
              more than the Health Points the player had before the fight.)
    """
    return f"{player.get_name()} lost the fight and lost {damage} Health Points"


def get_solar_eclipse_message(player, force_change):
    """Return the outcome message for a player that experienced a solar eclipse.

    force_change -- the actual change in the player's Force Points
                    (negative for a loss).
    """
    return (f"{player.get_name()} experienced a solar eclipse, "
            f"Force Points changed by {force_change:+d}")


def get_cosmic_tide_message(player, force_change, health_change):
    """Return the outcome message for a player that experienced a cosmic tide.

    force_change  -- the actual change in the player's Force Points
                     (negative for a loss).
    health_change -- the actual change in the player's Health Points
                     (negative for a loss).
    """
    return (f"{player.get_name()} was swept by the cosmic tide, "
            f"Force Points changed by {force_change:+d}, "
            f"Health Points changed by {health_change:+d}")


def print_leaderboard_message():
    """Print the header of the leaderboard."""
    print("Leaderboard:")


def print_leaderboard_entry(rank, player):
    """Print one line of the leaderboard.

    rank -- the player's position in the leaderboard, starting from 1.
    """
    print(f"{rank}. {player.describe()}")


def print_game_over():
    """Print the end-of-game message."""
    print("Game over!")


def print_winner(player):
    """Print the winner of the game."""
    print(f"The winner is {player.get_name()}!")
