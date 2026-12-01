"""Lectura de los datos públicos de GitHub. No necesita credenciales."""
import json
import re
import urllib.error
import urllib.request
from datetime import date

USER_AGENT = "profile-readme-builder"
MIN_DAYS = 300

_CELL = re.compile(r"<td\b[^>]*\bdata-date=\"\d{4}-\d{2}-\d{2}\"[^>]*>")
_ATTR = re.compile(r"\b(id|data-date)=\"([^\"]*)\"")
_TIP = re.compile(r"<tool-tip\b[^>]*\bfor=\"([^\"]+)\"[^>]*>([^<]*)</tool-tip>")
_COUNT = re.compile(r"^\s*([\d,.]+)\s+contribution")
_NONE = re.compile(r"^\s*No contributions")


def _get(url: str, token: str | None = None, headers: dict | None = None) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", "replace")


def parse_calendar(html: str) -> list[tuple[date, int]]:
    """Devuelve (día, contribuciones) en orden cronológico a partir del HTML del calendario."""
    dates = {}
    for cell in _CELL.findall(html):
        attrs = dict(_ATTR.findall(cell))
        if "id" in attrs:
            dates[attrs["id"]] = date.fromisoformat(attrs["data-date"])
    counts = {}
    for cell_id, text in _TIP.findall(html):
        match = _COUNT.match(text)
        if match:
            counts[cell_id] = int(re.sub(r"[,.]", "", match.group(1)))
        elif _NONE.match(text):
            counts[cell_id] = 0
        else:
            # Un texto desconocido no es un cero: mejor fallar y tirar del último dato bueno.
            raise ValueError(f"texto de calendario desconocido: {text.strip()[:40]!r}")
    days = sorted((day, counts[cell_id]) for cell_id, day in dates.items() if cell_id in counts)
    if len(days) < MIN_DAYS:
        raise ValueError(f"calendario ilegible: {len(days)} días")
    return days


def fetch_calendar(user: str) -> list[tuple[date, int]]:
    html = _get(f"https://github.com/users/{user}/contributions", headers={"X-Requested-With": "XMLHttpRequest"})
    return parse_calendar(html)


def fetch_repos(user: str, token: str | None) -> dict:
    """Repos públicos propios (sin forks) con sus estrellas."""
    api = "https://api.github.com"
    owned = json.loads(_get(f"{api}/users/{user}/repos?per_page=100&type=owner", token))
    repos = {f"{user}/{r['name']}": {"stars": r["stargazers_count"], "public": True} for r in owned if not r["fork"]}
    return {"public_repos": len(repos), "stars": sum(r["stars"] for r in repos.values()), "repos": repos}


def fetch_repo(full_name: str, token: str | None) -> dict:
    """Estado de un repo cualquiera; un repo que no existe o es privado vuelve como no público."""
    try:
        data = json.loads(_get(f"https://api.github.com/repos/{full_name}", token))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return {"stars": 0, "public": False}
        raise
    return {"stars": data["stargazers_count"], "public": not data["private"]}
