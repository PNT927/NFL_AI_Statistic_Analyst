from fastapi.testclient import TestClient
from app.api import app
from app.defense import SCORING_RULES
import pytest
import pandas as pd

client = TestClient(app)

@pytest.fixture
def sample_player_stats():
    player_stats = pd.DataFrame({
        "player_display_name": ["Bijan Robinson","Bijan Robinson", "Bijan Robinson", "Jahmyr Gibbs", "Jahmyr Gibbs",
                                "Jahmyr Gibbs", "Bijan Robinson"],
        "week": [1,2,3,1,2,3,19],
        "rushing_yards": [100, 85, 120, 90, 110, 80, 150],
        "season_type" : (["REG"] * 6 + ["POST"])
    })

    return player_stats

@pytest.fixture
def mock_player_stats(monkeypatch, sample_player_stats):
    monkeypatch.setattr("app.api.player_stats", sample_player_stats)

def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "NFL Statistics Analyst API is running"
    }


def test_invalid_player_endpoint():
    response = client.get(
        "/players/Fake%20Player/stats/passing_yards"
    )

    assert response.status_code == 400
    assert "not found" in response.json()["detail"]


def test_invalid_stat_endpoint():
    response = client.get(
        "/players/Patrick%20Mahomes/stats/flying_yards"
    )

    assert response.status_code == 400
    assert "not supported" in response.json()["detail"]


def test_fantasy_ppr_success():
    response = client.get(
        "/players/Bijan%20Robinson/fantasy/ppr/1"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["player"] == "Bijan Robinson"
    assert data["week"] == 1
    assert data["scoring"] == "ppr"
    assert data["fantasy_points"] == 31.3


def test_fantasy_invalid_scoring():
    response = client.get(
        "/players/Bijan%20Robinson/fantasy/super_ppr/1"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported scoring format"


def test_fantasy_player_not_found():
    response = client.get(
        "/players/Random%20Player/fantasy/ppr/1"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Player not found for the selected week"


def test_recent_fantasy_performance_endpoint():
    response = client.get(
        "/players/Bijan%20Robinson/fantasy/ppr/recent/3"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["player_name"] == "Bijan Robinson"
    assert data["scoring"] == "ppr"
    assert data["games_played"] == 3
    assert len(data["fantasy_scores"]) == 3
    assert data["total_points"] == sum(data["fantasy_scores"])
    assert data["average_points"] == round(data["total_points"] / 3, 2)


def test_recent_fantasy_endpoint_invalid_player():
    response = client.get(
        "/players/Unknown%20Player/fantasy/ppr/recent/3"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Player not found in regular-season data."


def test_recent_fantasy_endpoint_invalid_game_count():
    response = client.get(
        "/players/Bijan%20Robinson/fantasy/ppr/recent/0"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Number of games must be greater than zero."


def test_recent_fantasy_endpoint_invalid_scoring():
    response = client.get(
        "/players/Bijan%20Robinson/fantasy/invalid/recent/3"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported scoring format"

def test_stat_leaders_endpoint(mock_player_stats):
    response = client.get("/leaders/rushing_yards?limit=2")
    assert response.status_code == 200
    data = response.json()
    assert data["stat"] == "rushing_yards"
    assert data["limit"] == 2
    assert data["season"] == 2026

    assert len(data["leaders"]) == 2
    assert data["leaders"]["Bijan Robinson"] == 305
    assert data["leaders"]["Jahmyr Gibbs"] == 280

@pytest.mark.parametrize("limit", [0, -1])
def test_stat_leaders_invalid_limit(mock_player_stats, limit):
    url = f"/leaders/rushing_yards?limit={limit}"
    response = client.get(url)
    assert response.status_code == 400
    assert response.json()["detail"] == "Limit must be greater than zero."


def test_player_comparison_endpoint(mock_player_stats):
    url = "/compare?player1=Bijan%20Robinson&player2=Jahmyr%20Gibbs&stat=rushing_yards"
    response = client.get(url)
    assert response.status_code == 200
    data = response.json()


    assert data["player1"] == "Bijan Robinson"
    assert data["player1_total"] == 305
    assert data["player2"] == "Jahmyr Gibbs"
    assert data["player2_total"] == 280
    assert data["stat"] == "rushing_yards"
    assert data["leader"] == "Bijan Robinson"
    assert data["difference"] == 25

def test_player_comparison_invalid_player(mock_player_stats):
    url = "/compare?player1=Fake%20Player&player2=Jahmyr%20Gibbs&stat=rushing_yards"
    response = client.get(url)
    assert response.status_code == 400
    assert response.json()["detail"] == "Player Fake Player not found. Check the player's name and spelling."
#     or  assert "not found" in response.json()["detail"] which Checks part of the error message instead of the whole
#     thing

def test_recent_player_stats_endpoint(mock_player_stats):
    url = "/players/Bijan%20Robinson/stats/rushing_yards/recent?num_games=2"
    response = client.get(url)
    assert response.status_code == 200

    data = response.json()

    assert data["player"] == "Bijan Robinson"
    assert data["stat"] == "rushing_yards"
    assert data["num_games"] == 2
    assert data["season"] == 2026
    assert data["value"] == 205.0

@pytest.mark.parametrize("num_games", [0, -1])
def test_recent_player_stats_invalid_game_count(mock_player_stats, num_games):
    url = f"/players/Bijan%20Robinson/stats/rushing_yards/recent?num_games={num_games}"
    response = client.get(url)
    assert response.status_code == 400
    assert "must be greater than zero" in response.json()["detail"]


# Defensive analysis API tests

@pytest.fixture
def mock_defensive_data(monkeypatch):
    data = pd.DataFrame({
        "opponent_team": ["PHI", "PHI", "PHI", "PHI"],
        "position": ["RB", "RB", "QB", "RB"],
        "game_id": ["game1", "game1", "game2", "game3"],
        "season_type": ["REG", "REG", "REG", "POST"],
    })

    for stat in SCORING_RULES:
        data[stat] = 0

    data["rushing_yards"] = [100, 50, 20, 200]
    data["rushing_tds"] = [1, 0, 0, 1]
    data["receptions"] = [4, 2, 0, 3]

    monkeypatch.setattr("app.api.player_stats", data)


def test_defensive_stats_endpoint(mock_defensive_data):
    response = client.get("/defense/PHI/stats/rushing_yards")

    assert response.status_code == 200

    result = response.json()

    assert result["team"] == "PHI"
    assert result["stat"] == "rushing_yards"
    assert result["games_played"] == 2
    assert result["total_allowed"] == 170
    assert result["average_allowed"] == 85


@pytest.mark.parametrize("scoring, total, average", [
    ("standard", 21.0, 10.5),
    ("half_ppr", 24.0, 12.0),
    ("ppr", 27.0, 13.5),
])
def test_defense_fantasy_endpoint(
    mock_defensive_data, scoring, total, average
):
    response = client.get(
        f"/defense/PHI/fantasy/RB?scoring={scoring}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["scoring"] == scoring
    assert result["games_played"] == 2
    assert result["total_points_allowed"] == total
    assert result["average_points_allowed"] == average


def test_defense_default_scoring(mock_defensive_data):
    response = client.get("/defense/PHI/fantasy/RB")

    assert response.status_code == 200
    assert response.json()["scoring"] == "standard"
    assert response.json()["total_points_allowed"] == 21.0


@pytest.mark.parametrize("endpoint, expected_error", [
    (
        "/defense/XYZ/stats/rushing_yards",
        "not found"
    ),
    (
        "/defense/PHI/stats/week",
        "not supported"
    ),
    (
        "/defense/XYZ/fantasy/RB",
        "not found"
    ),
    (
        "/defense/PHI/fantasy/GK",
        "not supported"
    ),
    (
        "/defense/PHI/fantasy/RB?scoring=invalid",
        "Unsupported scoring format"
    ),
])
def test_invalid_defense_endpoints(
    mock_defensive_data, endpoint, expected_error
):
    response = client.get(endpoint)

    assert response.status_code == 400
    assert expected_error in response.json()["detail"]
