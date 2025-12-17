import json
import os
import sys

# Get the correct directory based on whether we're running from exe or source
if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    # Running as a bundled executable (e.g., via PyInstaller)
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    # Running as a standard Python script
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MATCH_FILE = os.path.join(BASE_DIR, 'match_data.json')
TOURNAMENTS_FILE = os.path.join(BASE_DIR, 'tournaments.json')

def default_state():
    """Returns the default dictionary structure for the match state."""
    return {
        "teams": {
            "teamA": {"name": "Team A", "players": [], "logo": ""},
            "teamB": {"name": "Team B", "players": [], "logo": ""}
        },
        "match_title": "Match",
        "start_time": "TBC",
        "battingTeam": "teamA",
        "totalRuns": 0,
        "wickets": 0,
        "overs": "0.0",
        "striker": {"name": "-", "runs": 0, "balls": 0, "image": ""},
        "nonStriker": {"name": "-", "runs": 0, "balls": 0, "image": ""},
        "bowler": "-",
        "next_batsman_index": 0,
        "bowler_index": 0,
        "fall_of_wickets": [],
        "bowling_card": {},
        "runs_this_over": 0,
        "this_over_events": [],
        "partnership": {"runs": 0, "balls": 0},
        # Overlay visibility flags
        "player_card_visible": False,
        "partnership_visible": False,
        "target_visible": False,
        "runs_comparison_visible": False,
        # Match control fields
        "max_overs": None,    # integer or None for unlimited
        "max_wickets": None,  # integer or None for all out default
        "target": None,       # target for chasing team (set when innings ends)
        "innings_active": False,
        "innings_number": 1
    }

def load_state():
    """Loads match state from the JSON file, merging with defaults."""
    if not os.path.exists(MATCH_FILE):
        return default_state()
    try:
        with open(MATCH_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            state = default_state()
            state.update(data)
            return state
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading state file: {e}. Starting with a fresh state.")
        return default_state()

def save_state(state):
    """Saves the provided state dictionary to the JSON file."""
    try:
        with open(MATCH_FILE, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)
    except IOError as e:
        print(f'Failed to save match file: {e}')
    # If a packaged `dist/controller` folder exists (from the built exe), also
    # update the match_data.json there so a running packaged overlay sees
    # changes made by the controller while developing (python mode).
    try:
        possible = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist', 'controller', 'match_data.json')
        # Only attempt when the target path exists (avoid creating unexpected dirs)
        if os.path.exists(os.path.dirname(possible)):
            try:
                with open(possible, 'w', encoding='utf-8') as f2:
                    json.dump(state, f2, indent=2)
            except IOError:
                # best-effort; don't raise
                pass
    except Exception:
        pass

def save_json_data(filename, data):
    """Saves a dictionary to a specified JSON file."""
    filepath = os.path.join(BASE_DIR, filename)
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except IOError as e:
        print(f'Failed to save data to {filename}: {e}')


def load_tournaments():
    """Loads tournaments metadata from the tournaments file."""
    if not os.path.exists(TOURNAMENTS_FILE):
        return {}
    try:
        with open(TOURNAMENTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading tournaments file: {e}. Returning empty list.")
        return {}


def save_tournaments(data):
    """Saves tournaments metadata to the tournaments file."""
    try:
        with open(TOURNAMENTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except IOError as e:
        print(f'Failed to save tournaments file: {e}')


def save_match_snapshot(match_id, state_data):
    """Saves a snapshot of a match state to a dedicated file.

    The file will be named `match_<match_id>.json` and placed in BASE_DIR.
    """
    filename = f"match_{match_id}.json"
    save_json_data(filename, state_data)


def load_match_snapshot(match_id):
    filename = f"match_{match_id}.json"
    filepath = os.path.join(BASE_DIR, filename)
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading match snapshot {match_id}: {e}")
        return None


def delete_match_snapshot(match_id):
    filename = f"match_{match_id}.json"
    filepath = os.path.join(BASE_DIR, filename)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
    except OSError as e:
        print(f"Failed to delete match snapshot {match_id}: {e}")
    return False


def delete_tournament(tournament_key):
    """Deletes a tournament metadata entry and optionally its match files."""
    tournaments = load_tournaments()
    if tournament_key not in tournaments:
        return False
    # Remove associated match files
    for match_id in tournaments[tournament_key].get('matches', []):
        try:
            delete_match_snapshot(match_id)
        except Exception:
            pass
    # Remove the tournament entry and persist
    tournaments.pop(tournament_key, None)
    save_tournaments(tournaments)
    return True