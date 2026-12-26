from fastapi import FastAPI, HTTPException
import nflreadpy as nfl

from app.stats import (get_player_stat, get_stat_leaders, compare_players, get_recent_player_stats)
from app.fantasy import calculate_fantasy_points, get_recent_fantasy_performance
from app.defense import get_fantasy_points_allowed, get_defensive_stats

app = FastAPI(title="NFL Statistics Analyst API")

# Load the 2026 NFL player statistics
player_stats = nfl.load_player_stats([2026]).to_pandas()


@app.get("/")
def home():
    return {"message": "NFL Statistics Analyst API is running"}


@app.get("/players/{player_name}/stats/{stat}")
def player_stat(player_name: str, stat: str):
    try:
        total = get_player_stat(player_stats, player_name, stat)

        return {
            "player": player_name,
            "stat": stat,
            "value": float(total),
            "season": 2026
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@app.get("/players/{player_name}/fantasy/{scoring}/{week}")
def fantasy(player_name: str, scoring: str, week: int):

    # Remove accidental spaces at beginning or end
    player_name = player_name.strip()

    # Find the player's statistics for the selected week
    player = player_stats[
        (player_stats["player_display_name"] == player_name)
        & (player_stats["week"] == week)
        & (player_stats["season_type"] == "REG")
        ]

    # Check whether the player was found
    if player.empty:
        raise HTTPException(
            status_code=404,
            detail="Player not found for the selected week"
        )

    # Convert the player's statistics into a dictionary
    player_data = player.iloc[0].to_dict()

    # Calculate fantasy points and handle invalid scoring formats
    try:
        points = calculate_fantasy_points(player_data, scoring)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Return the result as JSON
    return {
        "player": player_name,
        "week": week,
        "scoring": scoring,
        "fantasy_points": points
    }

@app.get("/players/{player_name}/fantasy/{scoring}/recent/{num_games}")
def recent_fantasy_performance(player_name: str, scoring: str, num_games: int):
    player_name = player_name.strip()

    try:
        result = get_recent_fantasy_performance(player_stats, player_name, num_games, scoring)
        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/leaders/{stat}")
def stat_leaders(stat: str, limit: int=10):

    try:
        leaders = get_stat_leaders(player_stats, stat, limit)
        leaders_dict = leaders.to_dict()

        return {
            "stat": stat,
            "limit": limit,
            "season": 2026,
            "leaders": leaders_dict
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@app.get("/compare")
def player_comparison(player1: str, player2: str, stat: str):
    try:
        comparison_result = compare_players(player_stats, player1, player2, stat)
        return comparison_result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/players/{player_name}/stats/{stat}/recent")
def recent_player_stats(player_name: str, stat: str, num_games: int=3):
    try:
        recent_total = get_recent_player_stats(player_stats, player_name, stat, num_games)
        return{
            "player": player_name,
            "stat": stat,
            "num_games": num_games,
            "season": 2026,
            "value": float(recent_total)
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@app.get("/defense/{team}/stats/{stat}")
def defense_stats(team: str, stat: str):
    try:
        defensive_results = get_defensive_stats(player_stats, team, stat)
        return defensive_results
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/defense/{team}/fantasy/{position}")
def defense_fantasy(team: str, position: str, scoring: str = "standard"):
    try:
        defensive_result = get_fantasy_points_allowed(player_stats, team, position, scoring)
        return defensive_result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
