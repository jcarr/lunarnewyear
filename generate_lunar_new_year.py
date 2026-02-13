#!/usr/bin/env python3
"""Generate an ICS calendar file with Lunar New Year dates from 2025 to 2099."""

import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


def ensure_ephem():
    """Import ephem, installing it first if necessary."""
    try:
        import ephem
        return ephem
    except ImportError:
        print("Installing ephem library...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "ephem"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        import ephem
        return ephem


ANIMALS = [
    "Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake",
    "Horse", "Goat", "Monkey", "Rooster", "Dog", "Pig",
]

ELEMENTS = ["Wood", "Fire", "Earth", "Metal", "Water"]


def zodiac_animal(year):
    """Return the Chinese zodiac animal for the given Gregorian year."""
    return ANIMALS[(year - 4) % 12]


def zodiac_element(year):
    """Return the Chinese zodiac element for the given Gregorian year."""
    return ELEMENTS[((year - 4) % 10) // 2]


def lunar_new_year(ephem, year):
    """Return the Gregorian date of Lunar New Year for *year*.

    The Chinese calendar defines month 11 as the lunation containing the
    winter solstice.  Lunar New Year is the first day of the second lunation
    after month 11 begins.

    When 13 lunations fall between two successive winter-solstice months a
    leap month is inserted.  A simple range check (Jan 21 – Feb 21) catches
    this and advances one extra lunation when needed.
    """
    # Winter solstice of the preceding December
    ws = ephem.next_solstice(ephem.Date(f"{year - 1}/12/1"))

    # New moon on or before the solstice = start of month 11
    nm11 = ephem.previous_new_moon(ws)

    # Two lunations forward = tentative Lunar New Year
    nm = ephem.next_new_moon(nm11 + 1)
    nm = ephem.next_new_moon(nm + 1)

    # Convert UTC to China Standard Time (UTC+8) and extract the date
    d = ephem.Date(nm).datetime() + timedelta(hours=8)
    result = d.date()

    # If the candidate falls before Jan 21 a leap month was skipped;
    # advance one more lunation.
    if result < date(year, 1, 21):
        nm = ephem.next_new_moon(nm + 1)
        d = ephem.Date(nm).datetime() + timedelta(hours=8)
        result = d.date()

    return result


def generate_ics(dates, path):
    """Write an ICS calendar file for the given {year: date} mapping."""
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Lunar New Year Calendar//EN",
        "CALSCALE:GREGORIAN",
        "X-WR-CALNAME:Lunar New Year",
    ]

    for year, d in sorted(dates.items()):
        animal = zodiac_animal(year)
        element = zodiac_element(year)
        dtstart = d.strftime("%Y%m%d")
        dtend = (d + timedelta(days=1)).strftime("%Y%m%d")
        summary = f"Lunar New Year \u2013 Year of the {element} {animal}"

        lines += [
            "BEGIN:VEVENT",
            f"UID:lunar-new-year-{year}@lunarnewyear",
            f"DTSTAMP:{now}",
            f"DTSTART;VALUE=DATE:{dtstart}",
            f"DTEND;VALUE=DATE:{dtend}",
            f"SUMMARY:{summary}",
            f"DESCRIPTION:Lunar New Year {year} ({element} {animal})",
            "TRANSP:TRANSPARENT",
            "END:VEVENT",
        ]

    lines.append("END:VCALENDAR")
    path.write_text("\r\n".join(lines) + "\r\n")


def main():
    ephem = ensure_ephem()

    start_year = 2025
    end_year = 2099

    print(f"Calculating Lunar New Year dates from {start_year} to {end_year} ...")
    print()

    dates = {}
    for year in range(start_year, end_year + 1):
        d = lunar_new_year(ephem, year)
        animal = zodiac_animal(year)
        element = zodiac_element(year)
        dates[year] = d
        print(f"  {year}  {d.strftime('%b %d')}  {element} {animal}")

    output = Path(__file__).resolve().parent / "lunar_new_year.ics"
    generate_ics(dates, output)
    print(f"\nWrote {len(dates)} events to {output}")


if __name__ == "__main__":
    main()
