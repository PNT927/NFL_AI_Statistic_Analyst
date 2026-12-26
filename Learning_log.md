# NFL Statistics Analyst — Learning Log

## Project Goal
Develop an AI-powered NFL statistics and fantasy analysis application using Python, real NFL data, FastAPI and eventually LLM tool calling.

## Sessions 1–3: Statistics Engine and Testing

**Built**
- Functions to retrieve player statistics, identify statistical leaders, calculate recent-game totals and compare players.
- Initial automated tests using pytest.

**Learned**
- Filtering, grouping and aggregating data.
- Using `assert` to verify results.
- Using `pytest.raises()` to check expected errors.
- The importance of validating inputs before processing them.

**CV value:** Developed reusable Python functions for analysing NFL player statistics and introduced automated unit testing.

## Session 4: Validation and Edge Cases — Completed

**Built**
- Additional tests for invalid inputs, tied players and different comparison outcomes.

**Learned**
- Boundary conditions such as `num_games <= 0`.
- Dictionary keys versus variables.
- The difference between application validation and testing.

**Verified**
- 10/10 pytest tests passed.
- Changes committed and pushed to GitHub.
- Commit: `ea075a5`.

**CV value:** Expanded automated test coverage for normal and edge-case behaviour using pytest.

## Session 5: FastAPI and Real NFL Data — In Progress

**Built**
- Created `app/api.py`.
- Implemented a home endpoint and a player-statistics endpoint.
- Integrated real 2026 NFL statistics using `nflreadpy`.
- Connected FastAPI to the existing `get_player_stat()` function.
- Implemented HTTP error handling.

**Learned**
- API: Allows software applications to communicate.
- Endpoint: A URL route that exposes functionality.
- GET: HTTP method used to request information.
- JSON: Structured format for exchanging data.
- Uvicorn: Runs the FastAPI application.
- HTTP 400: Indicates an invalid request.

**Verified**
- Loaded 8,428 NFL player-statistic records.
- Retrieved Patrick Mahomes' passing yards from the loaded dataset.
- Successfully accessed the Swagger documentation at `/docs`.
- Confirmed invalid player names and statistics produce the expected error responses.

**Problems and Solutions**
- FastAPI and Uvicorn were initially missing. Installed them into the project's virtual environment and verified their installation.

**CV value:** Developed REST API endpoints using FastAPI to expose real NFL player statistics through JSON responses, including input validation and error handling.

**Remaining Tasks**
- Add automated FastAPI endpoint tests.
- Update `requirements.txt`.
- Review and commit Session 5 changes.

## Future Sessions

- Fantasy scoring
- Recent performance analysis
- Opponent matchup analysis
- Fantasy player comparisons
- AI integration
- Web interface
- Data refresh, testing and deployment

## Session 6 — NFL Fantasy Scoring Engine

### What I built
- Developed `app/fantasy.py` to calculate NFL fantasy points.
- Implemented standard, half-PPR and full-PPR scoring.
- Integrated real 2026 NFL statistics using nflreadpy and Pandas.
- Added a FastAPI endpoint to calculate weekly player fantasy points.
- Created automated tests for scoring calculations and API responses.

### Python concepts learned
- Dictionaries and key-value pairs.
- Functions, parameters and return values.
- For loops and conditional statements.
- `.get()`, `.copy()`, `.strip()`, `.iloc[0]` and `.to_dict()`.
- Pandas DataFrame filtering.
- Error handling using `try/except`.
- API endpoints, JSON responses and HTTP status codes.
- Automated testing using pytest.

### Problems solved
- Corrected mismatched dataset column names.
- Used `fumbles_lost_total` to avoid double-counting turnovers.
- Fixed a player lookup issue caused by trailing whitespace.
- Implemented appropriate HTTP responses for invalid requests.

### Verification
- Bijan Robinson Week 1 PPR: 31.3 calculated points.
- Dataset reference: 31.3 points.
- Swagger API requests returned the expected 200, 400 and 404 statuses.
- All 21 automated tests passed.
- One non-blocking dependency deprecation warning remains.

### What I should remember
The API receives a request, filters the dataset, converts the selected player record into a dictionary, passes it to the scoring function and returns the result as JSON.

Automated tests verify that the application behaves correctly for both valid and invalid inputs.


## Session 7 – Recent Fantasy Performance
Date: 14 November 2026

### Implemented
- Recent fantasy performance function.
- Regular-season filtering and game selection.
- Total and average fantasy points.
- Individual game fantasy scores.
- Input validation and exception handling.
- Recent fantasy performance FastAPI endpoint.
- Seven additional fantasy engine tests.
- Four additional API tests.

### Concepts learned
- Pandas iterrows() and to_dict().
- Selecting recent records using sort_values() and head().
- Python list manipulation using append().
- Calculating totals and averages using sum() and len().
- Returning structured dictionaries.
- Reusing existing functions.
- Positional and keyword arguments.
- Testing exceptions using pytest.raises().
- Automated API testing using TestClient.

### Challenges
- Constructing functions independently.
- Creating DataFrames from dictionaries.
- Remembering the order of function arguments.
- Understanding how to isolate invalid inputs during testing.

### Results
- All 32 automated tests passed.
- Successful API requests returned HTTP 200.
- Invalid inputs returned HTTP 400.


## Session 8 - FastAPI Integration
**Completed:** 7 December 2026

### Objectives Completed
- Reviewed existing backend functionality.
- Implemented the statistics leaderboard API endpoint.
- Implemented the player comparison API endpoint.
- Implemented the recent player statistics API endpoint.
- Added configurable leaderboard limits.
- Standardised regular-season filtering across statistics functions.
- Manually tested the new endpoints using Swagger.
- Added 13 automated test cases.
- Successfully ran the complete test suite.

### Concepts Learned
- FastAPI path and query parameters.
- Default function parameters.
- HTTP exception handling.
- Accessing nested dictionaries.
- Pandas Series: `.index` and `.iloc`.
- Running individual pytest tests.
- Pytest parameterization using `@pytest.mark.parametrize`.
- Reusable test fixtures using `@pytest.fixture`.
- Using monkeypatch to temporarily replace live data.
- Deterministic testing with fixed sample datasets.
- Combining Python lists using the `+` operator.

### Testing Results
- Previous test count: 32
- New test count: 45
- Failed tests: 0
- All tests passed.

### Areas for Further Practice
- Accessing nested data structures.
- Distinguishing between Pandas Series and DataFrames.
- Writing tests independently.
- Understanding fixtures and monkeypatch.




# Session 9 - Defensive Matchup Analysis

### Objectives Completed
- Explored defensive matchup data using Pandas.
- Created a defensive analysis module (`app/defense.py`).
- Calculated total and average defensive statistics allowed.
- Calculated fantasy points allowed by position.
- Supported Standard, Half-PPR and PPR scoring.
- Integrated defensive analysis into FastAPI.
- Added 14 unit tests and 10 API tests.

### Concepts Learned and Reinforced
- Counting unique games using `.nunique()`.
- Tuple unpacking in for loops.
- Dynamic DataFrame filtering.
- Reusing existing fantasy scoring functions.
- Handling missing values and missing columns.
- Negative testing and edge cases.
- FastAPI path and query parameters.
- Exception handling.
- Pytest fixtures, parameterisation and monkeypatching.

### New API Endpoints
- GET `/defense/{team}/stats/{stat}`
- GET `/defense/{team}/fantasy/{position}`

### Challenges
- Remembering Pandas filtering syntax.
- Combining multiple operations inside loops.
- Incorrect automatic imports in PyCharm.
- Repetitive manual testing increased development time.

### Improvements Going Forward
- Practise unfamiliar concepts before reusing code.
- Reduce repetitive implementation exercises.
- Use automated tests for most validation scenarios.
- Revisit automated API testing in Session 10.

### Known Limitations
- Defensive analysis currently uses regular-season data only.
- Missing position records are treated as zero fantasy points.
- Broader data-quality validation remains outstanding.

### Next Session
Session 10 - Fantasy Recommendation Engine
