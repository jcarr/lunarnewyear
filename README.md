# Lunar New Year Calendar Generator

Generate an ICS calendar file with Lunar New Year dates from 2025 to 2099, including the Chinese zodiac animal and element for each year.

## Usage

```sh
python3 generate_lunar_new_year.py
```

This produces `lunar_new_year.ics` in the same directory. Import it into any calendar app (Apple Calendar, Google Calendar, Outlook, etc.).

## Requirements

- Python 3
- [ephem](https://pypi.org/project/ephem/) (installed automatically if missing)

## How it works

The script uses the [PyEphem](https://rhodesmill.org/pyephem/) astronomy library to compute the precise new moon dates relative to the winter solstice each year. Lunar New Year falls on the second new moon after the start of the 11th lunar month (the lunation containing the winter solstice), with leap month correction applied when needed. All new moon times are converted to China Standard Time (UTC+8) to determine the correct calendar date.

Each event includes the year's zodiac animal and element (e.g. "Wood Snake", "Fire Horse") from the traditional 60-year cycle.
