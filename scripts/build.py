"""Dibuja todas las tarjetas y el README. Lo ejecuta la Action cada noche."""
import json
import os
import sys
from datetime import date
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import checks, github_data, readme, stats
from scripts.cards import github, hero, opensource, path, work

ROOT = Path(__file__).resolve().parent.parent
STALE_DAYS = 3
THEMES = ("light", "dark")


def _write(target: Path, content: str) -> None:
    if not target.exists() or target.read_text(encoding="utf-8") != content:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def _load_state(root: Path) -> dict | None:
    file = root / "scripts" / "state.json"
    if not file.exists():
        return None
    state = json.loads(file.read_text())
    state["days"] = [(date.fromisoformat(day), count) for day, count in state["days"]]
    return state


def _fetch_repos(profile: dict, token: str | None, fetch_repos, fetch_repo) -> dict:
    repos = fetch_repos(profile["user"], token)
    for item in profile["open_source"]["items"]:
        if item["repo"] not in repos["repos"]:
            repos["repos"][item["repo"]] = fetch_repo(item["repo"], token)
    return repos


def main(argv: list[str], root: Path = ROOT, today: date | None = None, fetch_calendar=github_data.fetch_calendar,
         fetch_repos=github_data.fetch_repos, fetch_repo=github_data.fetch_repo) -> int:
    today = today or stats.today_madrid()
    profile = json.loads((root / "profile.json").read_text(encoding="utf-8"))
    state = _load_state(root)
    offline = "--offline" in argv
    token = os.environ.get("GITHUB_TOKEN")

    # El estado de Sandy y la racha se juzgan en el día en que se leyó el dato: con un dato guardado,
    # "ayer" respecto a hoy sería un día a medias y saldría siempre dormida.
    days, fetched_at = None, None
    if not offline:
        try:
            days, fetched_at = fetch_calendar(profile["user"]), today
        except Exception as error:
            print(f"aviso: no se pudo leer el calendario ({error}); se usa el último dato guardado")
    if days is None:
        if state is None:
            print("error: sin calendario y sin datos guardados; no se dibuja nada")
            return 1
        days, fetched_at = state["days"], date.fromisoformat(state["fetched_at"])

    repos = None
    if not offline:
        try:
            repos = _fetch_repos(profile, token, fetch_repos, fetch_repo)
        except Exception as error:
            print(f"aviso: no se pudieron leer los repos ({error})")
    if repos is None and state is not None:
        repos = state.get("repos")

    ctx = {
        "profile": profile, "days": days, "weeks": stats.weekly_totals(days), "total": sum(count for _, count in days),
        "streaks": stats.streaks(days, fetched_at), "repos": repos, "dog_state": stats.dog_state(days, fetched_at, profile["sandy"]),
    }

    drawn: dict[str, str] = {}
    cards: list[dict] = []
    for theme_name in THEMES:
        listing = []
        for slug, module in (("hero", hero), ("work", work), ("github", github), ("path", path)):
            svg, alt = module.render(ctx, theme_name)
            drawn[f"{slug}-{theme_name}"] = svg
            listing.append({"slug": slug, "alt": alt, "url": profile["linkedin"] if slug == "hero" else None})
        svg, alt = opensource.render_title(ctx, theme_name)
        drawn[f"open-source-{theme_name}"] = svg
        listing.append({"slug": "open-source", "alt": alt})
        for slug, svg, alt, url in opensource.render(ctx, theme_name):
            drawn[f"repo-{slug}-{theme_name}"] = svg
            listing.append({"slug": f"repo-{slug}", "alt": alt, "url": url, "group": True})
        cards = listing

    warnings = [f"{name}: {warning}" for name, svg in drawn.items() for warning in checks.check_svg(svg)]
    for warning in warnings:
        print(f"aviso de diseño: {warning}")

    assets = root / "assets"
    for name, svg in drawn.items():
        _write(assets / f"{name}.svg", svg)
    if assets.exists():
        for stray in assets.glob("*.svg"):
            if stray.stem not in drawn:
                stray.unlink()
    _write(root / "README.md", readme.render_readme(profile, cards))
    saved = {"fetched_at": fetched_at.isoformat(), "days": [[day.isoformat(), count] for day, count in days], "repos": repos}
    _write(root / "scripts" / "state.json", json.dumps(saved, separators=(",", ":")) + "\n")

    stale = (today - fetched_at).days
    if stale > STALE_DAYS:
        print(f"error: el calendario tiene {stale} días de antigüedad")
        return 1
    if "--check" in argv and warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
