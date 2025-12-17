"""Health check utility for the overlays.

Probes the configured overlay pages on http://localhost:8765/ and reports
missing pages or referenced assets (JS/CSS/images).

Usage:
    python ./scripts/health_check.py

This script uses the standard library only.
"""
import socket
import urllib.request
import urllib.error
import re

BASE = 'http://localhost:8765/'
PAGES = ['overlay.html', 'player_card.html', 'match_intro.html', 'full_squads.html']

ASSET_RE = re.compile(r"(?:src|href)=[\"']([^\"']+)[\"']")

def fetch(url, timeout=5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:
        return None, e

def collect_assets(html_bytes):
    text = html_bytes.decode('utf-8', errors='ignore')
    return [m.group(1) for m in ASSET_RE.finditer(text)]

def make_url(path):
    if path.startswith('http://') or path.startswith('https://'):
        return path
    if path.startswith('/'):
        return BASE.rstrip('/') + path
    return BASE + path.lstrip('./')

def port_open(host='127.0.0.1', port=8765, timeout=1.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        s.close()
        return True
    except Exception:
        return False

def main():
    if not port_open():
        print(f'ERROR: no process appears to be listening on http://localhost:8765')
        print('Make sure the controller is running (run run_all.ps1 or `python ./controller.py`)')
        sys.exit(3)

    missing = []
    print('Health check: probing pages and assets on', BASE)
    for page in PAGES:
        url = make_url(page)
        code, body = fetch(url)
        if code != 200:
            if isinstance(body, Exception):
                err = f'{type(body).__name__}: {body}'
            else:
                err = f'HTTP {code}'
            print(f'ERROR: {page} -> {err} (could not fetch page)')
            missing.append(page)
            continue
        print(f'OK: {page} (200)')
        assets = collect_assets(body)
        for a in assets:
            asset_url = make_url(a)
            code2, errbody = fetch(asset_url)
            if code2 != 200:
                if isinstance(errbody, Exception):
                    err2 = f'{type(errbody).__name__}: {errbody}'
                else:
                    err2 = f'HTTP {code2}'
                print(f'  MISSING: {a} -> {asset_url} ({err2})')
                missing.append(a)
            else:
                print(f'  OK: {a}')

    if missing:
        print('\nSummary: missing or unreachable assets/pages detected:')
        for m in missing:
            print(' -', m)
        sys.exit(2)
    else:
        print('\nAll checked pages and assets OK.')
        sys.exit(0)

if __name__ == '__main__':
    main()
