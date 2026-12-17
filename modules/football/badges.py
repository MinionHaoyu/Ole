"""Visual identities only. Soccer Data supplies all performance measures."""
from pathlib import Path

# ESPN's English Premier League team directory, keyed by Olé! club code.
CLUB_IDS = {
    'ARS':359, 'AVL':362, 'BOU':349, 'BRE':337, 'BHA':331, 'CHE':363, 'COV':388,
    'CRY':384, 'EVE':368, 'FUL':370, 'HUL':306, 'IPS':373, 'LEE':357, 'LIV':364,
    'MCI':382, 'MUN':360, 'NEW':361, 'NFO':393, 'SUN':366, 'TOT':367,
}
URLS = {code: f'https://a.espncdn.com/i/teamlogos/soccer/500/{team}.png'
        for code, team in CLUB_IDS.items()}
URLS['PL'] = 'https://a.espncdn.com/i/leaguelogos/soccer/500/23.png'
CACHE = Path(__file__).parent / 'assets' / 'badges'


def source(code):
    if code not in URLS:
        return None
    if (CACHE / f'{code}.png').is_file():
        return f'/football-assets/badges/{code}.png'
    return URLS[code]


if __name__ == '__main__':
    import requests

    CACHE.mkdir(exist_ok=True)
    with requests.Session() as session:
        for code, url in URLS.items():
            response = session.get(url, timeout=15)
            response.raise_for_status()
            if not response.content.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError(f'Invalid badge for {code}')
            (CACHE / f'{code}.png').write_bytes(response.content)
            print(code, len(response.content), flush=True)
