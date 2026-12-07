import pandas as pd
from app.stats import (get_player_stat, get_stat_leaders,get_recent_player_stats, compare_players)
import pytest


def test_get_player_stat():
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson", "Bijan Robinson", "Jahmyr Gibbs"],
        "week": [1, 2, 1],
        "rushing_yards": [100, 85, 120],
        "season_type": ["REG", "REG", "REG"]
    })

    result = get_player_stat(
        player_stats,
        "Bijan Robinson",
        "rushing_yards"
    )

    # Bijan has 100 + 85 = 185 rushing yards.
    # The test PASSES if the function returns 185.
    # The test FAILS if the function returns anything else.
    assert result == 185

# TEST 2: Check that an invalid player name is rejected.
def test_invalid_player():

    # Create a dataset containing only Bijan Robinson.
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson"],
        "rushing_yards": [100],
        "season_type": ["REG"]
    })

    # We EXPECT a ValueError because "Fake Player" isn't in the dataset.
    # The test PASSES if the function raises ValueError.
    # The test FAILS if the function doesn't raise ValueError.
    with pytest.raises(ValueError):
        get_player_stat(
            player_stats,
            "Fake Player",
            "rushing_yards"
        )

# TEST 3: Check that players are ranked by total receiving yards.
def test_get_stat_leaders():

    # Create a small dataset with known receiving yard totals.
    player_stats = pd.DataFrame({
        "player_display_name": [
            "CeeDee Lamb",
            "Ja'Marr Chase",
            "CeeDee Lamb",
            "Justin Jefferson",
            "Ja'Marr Chase"
        ],
        "week": [1, 1, 2, 1, 2],
        "receiving_yards": [100, 150, 80, 120, 90],
        "season_type": ["REG", "REG", "REG", "REG", "REG"]
    #     or you could do "season_type": ["REG"] * 5
    })

    # Call our leaderboard function.
    leaders = get_stat_leaders(player_stats, "receiving_yards")
    # Check that Ja'Marr Chase is first with 240 yards.
    assert leaders.index[0] == "Ja'Marr Chase"
    assert leaders.iloc[0] == 240

    # Check that CeeDee Lamb is second with 180 yards.
    assert leaders.index[1] == "CeeDee Lamb"
    assert leaders.iloc[1] == 180

# TEST 4: Check that an unsupported statistic is rejected.
def test_invalid_leaderboard_stat():

    # Create a small dataset containing only rushing yards.
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson"],
        "rushing_yards": [100],
        "season_type": ["REG"]

    })

    # We expect the function to raise a ValueError.
    # The test passes if the expected error occurs.
    with pytest.raises(ValueError):
        get_stat_leaders(player_stats, "flying_yards")

# TEST 5: Check passing yards across a player's two most recent games.
def test_get_recent_player_stats():

    # Create four weeks of sample passing statistics.
    player_stats = pd.DataFrame({
        "player_display_name": [
            "Patrick Mahomes",
            "Patrick Mahomes",
            "Patrick Mahomes",
            "Patrick Mahomes"
        ],
        "week": [1, 2, 3, 4],
        "passing_yards": [250, 300, 275, 325],
        "season_type": ["REG", "REG", "REG", "REG"]
    })

    # Calculate passing yards from the two most recent games.
    result = get_recent_player_stats(
        player_stats,
        "Patrick Mahomes",
        "passing_yards",
        2
    )

    # Check that weeks 4 and 3 add up to 600 yards.
    assert result == 600

# TEST 6: Check that two players are compared correctly.
def test_compare_players():

    # Create a dataset with two weeks of rushing statistics.
    player_stats = pd.DataFrame({
        "player_display_name": [
            "Bijan Robinson",
            "Jahmyr Gibbs",
            "Bijan Robinson",
            "Jahmyr Gibbs"
        ],
        "week": [1, 1, 2, 2],
        "rushing_yards": [120, 90, 85, 110],
        "season_type": ["REG", "REG", "REG", "REG"]
    })

    # Compare both players' total rushing yards.
    result = compare_players(
        player_stats,
        "Bijan Robinson",
        "Jahmyr Gibbs",
        "rushing_yards"
    )

    assert result["player1_total"] == 205
    assert result["player2_total"] == 200
    # Check that Bijan Robinson is the leader.
    assert result["leader"] == "Bijan Robinson"

    # Check that the difference is 5 yards.
    assert result["difference"] == 5

# TEST 7: Check that an unsupported player statistic is rejected.
def test_invalid_player_stat():

    # Create a dataset with one player and one available statistic.
    player_stats = pd.DataFrame({
        "player_display_name": ["Patrick Mahomes"],
        "passing_yards": [300],
        "season_type": ["REG"]
    })

    # We expect a ValueError because rushing_yards is not a column.
    with pytest.raises(ValueError):
        get_player_stat(
            player_stats,
            "Patrick Mahomes",
            "rushing_yards"
        )

# TEST 8: Check that a tie between two players is handled correctly.
def test_compare_players_tie():

    # Create a dataset where both players finish with 180 rushing yards.
    player_stats = pd.DataFrame({
        "player_display_name": [
            "Bijan Robinson",
            "Jahmyr Gibbs",
            "Bijan Robinson",
            "Jahmyr Gibbs"
        ],
        "week": [1, 1, 2, 2],
        "rushing_yards": [100, 120, 80, 60],
        "season_type": ["REG", "REG", "REG", "REG"]
    })

    # Compare both players.
    result = compare_players(
        player_stats,
        "Bijan Robinson",
        "Jahmyr Gibbs",
        "rushing_yards"
    )
    # Check that both players have the same total.
    assert result["player1_total"] == 180
    assert result["player2_total"] == 180

    # Check that the comparison identifies a tie.
    assert result["leader"] == "Tie"
    # Check that the difference is zero.
    assert result["difference"] == 0

# TEST 9: Check that requesting zero recent games raises an error.
def test_recent_player_stats_zero_games():

    # Create a small dataset containing one valid player.
    player_stats = pd.DataFrame({
        "player_display_name": ["Patrick Mahomes"],
        "week": [1],
        "passing_yards": [300],
        "season_type": ["REG"]
    })

    # We expect a ValueError because zero games is invalid.
    with pytest.raises(ValueError):
        get_recent_player_stats(
            player_stats,
            "Patrick Mahomes",
            "passing_yards",
            0
        )


def test_compare_players_second_player_wins():
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson", "Jahmyr Gibbs"],
        "rushing_yards": [80, 120],
        "season_type": ["REG", "REG"]
    })

    result = compare_players(
        player_stats,
        "Bijan Robinson",
        "Jahmyr Gibbs",
        "rushing_yards"
    )

    assert result["leader"] == "Jahmyr Gibbs"
    assert result["difference"] == 40

def test_regular_season_filtering():
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson", "Bijan Robinson", "Bijan Robinson"],
        "week": [1, 2, 19],
        "rushing_yards": [100, 85, 150],
        "season_type": ["REG", "REG", "POST"]
    })

    result = get_player_stat(
        player_stats,
        "Bijan Robinson",
        "rushing_yards"
    )

    assert result == 185

def test_get_stat_leaders_limit():
    player_stats = pd.DataFrame({
        "player_display_name": ["CeeDee Lamb", "Ja'Marr Chase", "Justin Jefferson", "A.J. Brown"],
        "receiving_yards": [180, 240, 120, 200],
        "season_type": ["REG", "REG", "REG", "REG"]
    })

    result = get_stat_leaders(
        player_stats,
        "receiving_yards",
        2
    )
    assert len(result) == 2
    assert result.index[0] == "Ja'Marr Chase"
    assert result.index[1] == "A.J. Brown"

@pytest.mark.parametrize("limit", [0, -1])
# ^^^ allows us to run same test with different inputs
def test_get_stat_leaders_invalid_limit(limit):
    player_stats = pd.DataFrame({
        "player_display_name" : ["Bijan Robinson", "Jahmyr Gibbs"],
        "rushing_yards": [100, 120],
        "season_type": ["REG"]*2
    })

    with pytest.raises(ValueError):
        get_stat_leaders(
            player_stats,
            "rushing_yards",
            limit
        )

def test_get_stat_leaders_regular_season():
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson", "Jahmyr Gibbs", "Bijan Robinson"],
        "rushing_yards": [100, 120, 150],
        "season_type": ["REG", "REG", "POST"]
    })

    result = get_stat_leaders(
        player_stats,
        "rushing_yards"
    #     ommitted the limit as it just defaults to 10 anyway
    )

    assert result.index[0] == "Jahmyr Gibbs"
    assert result.index[1] == "Bijan Robinson"
    assert result.iloc[0] == 120
    assert result.iloc[1] == 100