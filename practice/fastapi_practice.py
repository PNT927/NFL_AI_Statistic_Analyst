from fastapi import FastAPI, Path, HTTPException, status
from typing import Optional
from pydantic import BaseModel

class PlayerModel(BaseModel):
    name: str
    team: str
    position: str
    age: Optional[int] = None

class UpdatePlayerModel(BaseModel):
    name: Optional[str]= None
    team: Optional[str]= None
    position: Optional[str]= None
    age: Optional[int]= None
#   we put Optional in case we may want to only update one of the fields
app = FastAPI()

# @app.get("/")
# def home():
#     return {"TEST": "Welcome to the NFL Statistics API"}
#
# @app.get("/about")
# def about():
#     return {"Data: about"}

roster = {
    1: {
        "name": "Patrick Mahomes",
        "team": "KC",
        "position": "QB",
        "age": 31
    },
    2: {
        "name": "Josh Allen",
        "team": "BUF",
        "position": "QB",
        "age": 30
    },
    3: {
        "name": "Bijan Robinson",
        "team": "ATL",
        "position": "RB",
        "age": 24
    },
    4: {
        "name": "Ja'Marr Chase",
        "team": "CIN",
        "position": "WR",
        "age": 26
    },
    5: {
        "name": "Jahmyr Gibbs",
        "team": "DET",
        "position": "RB",
        "age": 24
    }
}

# Retrieve a specific player using their unique ID
@app.get("/get-player1/{player_id}")
def get_player_by_id(player_id: int):
    return roster[player_id]

    # To retrieve only the player's name:
    # return roster[player_id]["name"]

# One path parameter and one query parameter (position is a field name here)
@app.get("/get-player/{player_id}/")
def get_player_field_query(player_id: int, position: str):
    return roster[player_id][position]
# this will return just "QB"



# Using Path parameter (import/add path to import)
@app.get("/get-player/{player_id}")
def get_validated_player(player_id: int = Path(..., description= "ID of player you want to choose", ge=1)):
    return roster[player_id]

# when you go to docs it allows you to input the number of ID you want to choose
# ge = 1 means you can only put a number greater than or equal to 1
# lt = less than, gt = greater tha, le = less than, ge = greater than


# using Query Parameters ex "youtube.com/watch?v=..."
@app.get("/get-position")
def get_first_player_by_position(position: str):
    for player_id in roster:
        if roster[player_id]["position"] == position:
            return roster[player_id]
    return {"Data": "not found"}


# Return a list of players matching the requested position


# Filtering roster using query parameters
@app.get("/get-player-position")
def get_players_by_position(position: str):
    matched_players = []

    for player_id in roster:
        if roster[player_id]["position"] == position:
            matched_players.append(roster[player_id])

    if not matched_players:
        return {"Data": "not found"}

    return matched_players


# Using both path and query parameters
@app.get("/get-position1/{player_id}")
def get_player_by_id_and_position(player_id: int, position: str):
    if player_id in roster:
        if roster[player_id]["position"] == position:
            return roster[player_id]

    return {"Data": "not found"}

# request
@app.post("/create-player/{player_id}")
def create_player(player_id: int, new_player: PlayerModel):
    if player_id in roster:
        return {"error":"player_id already exists"}


    # Alternative: manually build the dictionary.
    # roster[player_id] = {"name": new_player.name, "team": new_player.team,
    #                      "position": new_player.position, "age": new_player.age}

    # Convert the request object, then store the dictionary.
    player_data = new_player.model_dump()
    roster[player_id] = player_data

    return roster[player_id]

# UPDATING
# Updating an existing player
@app.put("/update-player/{player_id}")
def update_player(player_id: int, updated_player: UpdatePlayerModel):
    if player_id not in roster:
        return {"error": "Player ID does not exist"}

    updated_data = updated_player.model_dump(exclude_unset=True)
    roster[player_id].update(updated_data)

    return roster[player_id]
# Method	                                Purpose
# .model_dump()	                            Converts a Pydantic model into a dictionary.
# exclude_unset=True	                    Excludes fields that were not supplied in the request.
# .update()	                                Updates an existing Python dictionary with new values.

@app.delete("/delete-player/{player_id}")
def delete_player(player_id: int = Path(..., description="ID of player you want to delete")):
    if player_id not in roster:
        return {"error": "Player ID does not exist"}

    del roster[player_id]
    return {"message": "Player has been deleted"}

# Exception Handling
@app.get("/get-position2/{player_id}")
def get_player_by_id_and_position2(player_id: int, position: str):
    if player_id in roster:
        if roster[player_id]["position"] == position:
            return roster[player_id]

    raise HTTPException(status_code=404, detail="Player with the specified ID and position not found")