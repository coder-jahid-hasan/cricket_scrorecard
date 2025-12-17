from state_manager import default_state, save_state, MATCH_FILE
import os
s = default_state()
s['totalRuns'] = 4242
save_state(s)
print('Wrote main:', os.path.exists(MATCH_FILE), MATCH_FILE)
dp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist', 'controller', 'match_data.json')
dp = os.path.abspath(dp)
print('Dist path:', dp, 'exists:', os.path.exists(dp))
if os.path.exists(MATCH_FILE):
    print('Main size:', os.path.getsize(MATCH_FILE))
if os.path.exists(dp):
    print('Dist size:', os.path.getsize(dp))
