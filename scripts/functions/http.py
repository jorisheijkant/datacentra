import time

import requests


def get_with_retry(client, url, **kwargs):
    error = None
    for attempt in range(6):
        try:
            response = client.get(url, timeout=120, **kwargs)
            if response.status_code < 500:
                response.raise_for_status()
                return response
            error = f"{response.status_code} {response.text[:300]}"
        except (requests.ConnectionError, requests.Timeout) as exception:
            error = str(exception)
        time.sleep(2 ** attempt)
    raise RuntimeError(f"Giving up on {url}: {error}")
