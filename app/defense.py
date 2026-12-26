from app.fantasy import calculate_fantasy_points, SCORING_RULES

SUPPORTED_DEFENSIVE_STATS = [
    "passing_yards",
    "passing_tds",
    "rushing_yards",
    "rushing_tds",
    "receiving_yards",
    "receiving_tds",
    "receptions",
]

SUPPORTED_POSITIONS = [
    "QB",
    "RB",
    "WR",
    "TE",
]


def get_defensive_stats(player_stats, team, stat):

    if stat not in SUPPORTED_DEFENSIVE_STATS:
        raise ValueError(f"Stat {stat} is not supported. ")

    if stat not in player_stats.columns:
        raise ValueError(f"statistic '{stat}' is not supported. ")

    mask = (player_stats["opponent_team"] == team) & (player_stats["season_type"] == "REG")
    opponent_data = player_stats[mask]

    if opponent_data.empty:
        raise ValueError(f"opponent team {team} not found in regular season data ")

    if opponent_data["game_id"].isna().any():
        raise ValueError(f"Missing game IDs found for {team}.")

    if opponent_data[stat].isna().any():
        raise ValueError(f"Missing statistic {stat} for {team}.")


    total_allowed = opponent_data[stat].sum()
    games_played = opponent_data["game_id"].nunique()

    if games_played == 0:
        raise ValueError(f"No valid game IDs found for {team}. ")

    average_allowed = total_allowed / games_played
    average_allowed = round(average_allowed, 2)


    return {
        "team": team,
        "stat": stat,
        "games_played": games_played,
        "total_allowed": float(total_allowed),
        "average_allowed": float(average_allowed),
    }

def get_fantasy_points_allowed(player_stats, team, position, scoring="standard"):
    if position not in SUPPORTED_POSITIONS:
        raise ValueError(f"Position {position} is not supported. ")

    if scoring not in ("standard", "half_ppr", "ppr"):
        raise ValueError("Unsupported scoring format")

    mask = (player_stats["opponent_team"] == team) & (player_stats["season_type"] == "REG")
    opponent_data = player_stats[mask]

    if opponent_data.empty:
        raise ValueError(f"opponent team {team} not found in regular season data ")

    if opponent_data["game_id"].isna().any():
        raise ValueError(f"Missing game IDs found for {team}.")

    games_played = opponent_data["game_id"].nunique()
    if games_played == 0:
        raise ValueError(f"No valid game IDs found for {team}. ")

    position_data = opponent_data[opponent_data["position"] == position]

    for stat in SCORING_RULES:
        if stat not in position_data.columns:
            raise ValueError (f"statistic '{stat}' is not supported. ")
        if position_data[stat].isna().any():
            raise ValueError (f"Missing statistic {stat} for {team}.")

    fantasy_scores = []
    for index, row in position_data.iterrows():
        player_record = row.to_dict()
        fantasy_points = calculate_fantasy_points(player_record, scoring)
        fantasy_scores.append(fantasy_points)

    total_points_allowed = round(sum(fantasy_scores), 2)
    average_points_allowed = total_points_allowed / games_played
    average_points_allowed = round(average_points_allowed, 2)

    return {
        "team": team,
        "position": position,
        "scoring": scoring,
        "games_played": games_played,
        "total_points_allowed": float(total_points_allowed),
        "average_points_allowed": float(average_points_allowed),
    }
