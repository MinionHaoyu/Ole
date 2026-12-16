from pathlib import Path
import requests

BASE = "https://openboxing.org/api"
DB = Path(__file__).with_name("bcdi.db")


def fetch():
    data = {}
    for key in ("champions", "reigns", "bouts"):
        url = f"{BASE}/{key}/all/index.json"
        try:
            response = requests.get(url, timeout=45)
            response.raise_for_status()
            rows = response.json()
            if not isinstance(rows, list) or not rows:
                raise ValueError("Expected a nonempty array")
        except (requests.RequestException, ValueError) as error:
            raise RuntimeError(f"{url}: {error}") from error
        data[key] = rows
        print(key, len(rows))
    return data
