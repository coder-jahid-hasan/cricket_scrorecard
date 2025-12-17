import state_manager

print('BASE_DIR:', state_manager.__file__)

# Create a dummy state and save
state = {
    'match_title': 'Test Match',
    'teams': {
        'teamA': {'name': 'Alpha', 'players': []},
        'teamB': {'name': 'Bravo', 'players': []}
    },
    'totalRuns': 123,
    'wickets': 2,
}

match_id = 'test123'
state_manager.save_match_snapshot(match_id, state)
print('Saved match snapshot', match_id)
loaded = state_manager.load_match_snapshot(match_id)
print('Loaded snapshot:', loaded.get('match_title'))

# Create a tournament entry and attach match
tournaments = state_manager.load_tournaments()
key = 'series_test'
if key not in tournaments:
    tournaments[key] = {'name': 'Series Test', 'best_of': 3, 'matches': []}

# avoid duplicate
if not any(m.get('id') == match_id for m in tournaments[key]['matches']):
    tournaments[key]['matches'].append({'id': match_id, 'label': 'Test Match'})

state_manager.save_tournaments(tournaments)
print('Saved tournaments:', state_manager.load_tournaments())
