"""Cálculos sobre el calendario de contribuciones."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

Days = list[tuple[date, int]]


def today_madrid() -> date:
    return datetime.now(ZoneInfo("Europe/Madrid")).date()


def weekly_totals(days: Days) -> list[int]:
    """Suma por semana, con la semana empezando en domingo como en el calendario de GitHub."""
    totals: dict[date, int] = {}
    for day, count in days:
        sunday = day - timedelta(days=(day.weekday() + 1) % 7)
        totals[sunday] = totals.get(sunday, 0) + count
    return [totals[week] for week in sorted(totals)]


def _run_ending(counts: dict[date, int], end: date) -> int:
    length = 0
    while counts.get(end, 0) > 0:
        length += 1
        end -= timedelta(days=1)
    return length


def streaks(days: Days, today: date) -> tuple[int, int]:
    """Racha actual y racha más larga. Un día en curso todavía vacío no rompe la racha."""
    counts = dict(days)
    end = today if counts.get(today, 0) > 0 else today - timedelta(days=1)
    longest = run = 0
    for _, count in days:
        run = run + 1 if count > 0 else 0
        longest = max(longest, run)
    return _run_ending(counts, end), longest


def dog_state(days: Days, today: date, cfg: dict) -> str:
    """Estado de Sandy según el último día cerrado: "sleep", "sit" o "happy"."""
    counts = dict(days)
    yesterday = today - timedelta(days=1)
    if counts.get(yesterday, 0) == 0:
        return "sleep"
    if _run_ending(counts, yesterday) >= cfg.get("happy_streak", 7):
        return "happy"
    return "sit"
