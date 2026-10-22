from httpx import get

def GetAlternanceData():
    response = get("https://api.apprentissage.beta.gouv.fr/api/job/v1/export",
        headers={"Authorization": f"Bearer {API_KEY}"}, timeout=50)
    response.raise_for_status()
    url : str = response.json()["url"]
    dest = get(url, timeout=230)
    dest.raise_for_status()
    return dest.json()

