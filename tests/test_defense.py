
import pandas as pd
import pytest

from app.defense import (
    get_defensive_stats,
    get_fantasy_points_allowed,
)
from app.fantasy import SCORING_RULES


@pytest.fixture
def sample_defensive_data():
    data = pd.DataFrame({
        "opponent_team": ["PHI"] * 5 + ["KC"],
        "position": ["RB", "RB", "QB", "WR", "RB", "RB"],
        "game_id": ["game1", "game1", "game2",
                    "game2", "game3", "game4"],
        "season_type": ["REG", "REG", "REG",
                        "REG", "POST", "REG"],
    })

    for stat in SCORING_RULES:
        data[stat] = 0

    data["rushing_yards"] = [100, 50, 20, 0, 200, 80]
    data["rushing_tds"] = [1, 0, 0, 0, 1, 0]
    data["receptions"] = [4, 2, 0, 5, 3, 2]

    return data


# Defensive statistics tests

def test_get_defensive_stats(sample_defensive_data):
    result = get_defensive_stats(
        sample_defensive_data, "PHI", "rushing_yards"
    )

    assert result["games_played"] == 2
    assert result["total_allowed"] == 170
    assert result["average_allowed"] == 85


@pytest.mark.parametrize("team, stat", [
    ("XYZ", "rushing_yards"),
    ("PHI", "week"),
    ("PHI", "invalid_stat"),
])
def test_invalid_defensive_stats(
    sample_defensive_data, team, stat
):
    with pytest.raises(ValueError):
        get_defensive_stats(
            sample_defensive_data, team, stat
        )


# Fantasy points allowed tests

@pytest.mark.parametrize("scoring, total, average", [
    ("standard", 21.0, 10.5),
    ("half_ppr", 24.0, 12.0),
    ("ppr", 27.0, 13.5),
])
def test_fantasy_points_allowed(
    sample_defensive_data, scoring, total, average
):
    result = get_fantasy_points_allowed(
        sample_defensive_data, "PHI", "RB", scoring
    )

    assert result["games_played"] == 2
    assert result["total_points_allowed"] == total
    assert result["average_points_allowed"] == average


@pytest.mark.parametrize("team, position, scoring", [
    ("XYZ", "RB", "ppr"),
    ("PHI", "GK", "ppr"),
    ("PHI", "RB", "invalid"),
])
def test_invalid_fantasy_inputs(
    sample_defensive_data, team, position, scoring
):
    with pytest.raises(ValueError):
        get_fantasy_points_allowed(
            sample_defensive_data, team, position, scoring
        )


def test_missing_game_ids(sample_defensive_data):
    sample_defensive_data["game_id"] = None

    with pytest.raises(ValueError):
        get_fantasy_points_allowed(
            sample_defensive_data, "PHI", "RB", "ppr"
        )


def test_missing_stat_values(sample_defensive_data):
    sample_defensive_data["rushing_yards"] = None

    with pytest.raises(ValueError):
        get_fantasy_points_allowed(
            sample_defensive_data, "PHI", "RB", "ppr"
        )


def test_missing_stat_column(sample_defensive_data):
    updated_data = sample_defensive_data.drop(
        columns=["rushing_yards"]
    )

    with pytest.raises(ValueError):
        get_fantasy_points_allowed(
            updated_data, "PHI", "RB", "ppr"
        )


def test_no_position_records(sample_defensive_data):
    result = get_fantasy_points_allowed(
        sample_defensive_data, "PHI", "TE", "ppr"
    )

    assert result["games_played"] == 2
    assert result["total_points_allowed"] == 0.0
    assert result["average_points_allowed"] == 0.0
