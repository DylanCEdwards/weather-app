from typing import Callable, Optional, Any, Iterator
import datetime
from Module1 import dataset, stats
from matplotlib.figure import Figure
import base64
from io import BytesIO

import logging
logger = logging.getLogger(__name__)

def process_input(city: str, filter_choice: str, month=None, year=None, starting_date=None, ending_date=None, season=None):
    filtered_summary = []
    error = None
    graph_title = "All-time"

    try:
        if filter_choice == 'month' and month:
            month = validate_input(month, int, lambda m: 1 <= m <= 12, "Month must be 1-12")
            filtered_summary = list(stats.temperature_summary(city, dataset.filter_by_month(month)))
            graph_title = f"{month_number_to_name(month)} (all years)"
        elif filter_choice == 'year' and year:
            year = validate_input(year, int, lambda y: 2000 <= y < 2010, "Year must be between 2000 and 2009")
            filtered_summary = list(stats.temperature_summary(city, dataset.filter_by_year(year)))
            graph_title = f"{year}"
        elif filter_choice == 'month-year' and month and year:
            month = validate_input(month, int, lambda m: 1 <= m <= 12, "Month must be 1-12")
            year = validate_input(year, int, lambda y: 2000 <= y < 2010, "Year must be between 2000 and 2009")
            filtered_summary = list(stats.temperature_summary(city, dataset.filter_by_month_and_year(month, year)))
            graph_title = f"{month_number_to_name(month)} {year}"
        elif filter_choice == 'date-range' and starting_date and ending_date:
            starting_date = validate_input(starting_date, lambda s: datetime.date.fromisoformat(s),
                                           lambda s: s <= datetime.date.fromisoformat("2009-12-31"),
                                           "Invalid start date")
            ending_date = validate_input(ending_date, lambda s: datetime.date.fromisoformat(s),
                                         lambda s, sd=starting_date: datetime.date.fromisoformat(
                                             "2009-12-31") >= s >= sd, "Invalid end date")
            filtered_summary = list(stats.temperature_summary(city, dataset.filter_by_date_range(starting_date, ending_date)))
            graph_title = f"{starting_date} to {ending_date}"
        elif filter_choice == 'season' and season:
            season = validate_input(season, lambda s: s.title(), lambda s: s in {"Winter", "Spring", "Summer", "Fall"},
                                    "Invalid season")
            filtered_summary = list(stats.temperature_summary(city, dataset.filter_by_season(season)))
            graph_title = f"{season} (all years)"
        elif filter_choice == 'all-time':
            filtered_summary = list(stats.temperature_summary(city))

    except ValueError as e:
        error = str(e)

    return {
        "city": city,
        "filter": filter_choice,
        "month": month,
        "year": year,
        "starting_date": starting_date,
        "ending_date": ending_date,
        "season": season,
        "summary": filtered_summary,
        "error": error,
        "graph": create_graph(filtered_summary, f"{city} - {graph_title}") if filtered_summary else None
    }

def validate_input(usr_input: str,
                    parser: Callable[[str], Any],
                    validator: Optional[Callable[[Any], bool]] = None,
                    error_msg: str = "Invalid input.") -> Any:

    try:
        val = parser(usr_input)
    except Exception as e:
        logger.error("Parsing failed for input %r: %s", usr_input, e)
        raise ValueError(error_msg)

    if validator is not None:
        try:
            valid = validator(val)
        except Exception as e:
            logger.error("Validation raised exception for input %r: %s", usr_input, e)
            raise ValueError(error_msg)
        if not valid:
            logger.warning("Validation failed for input %r", usr_input)
            raise ValueError(error_msg)

    return val

def create_graph(filtered_summary: Iterator[tuple[str, float]], graph_title: str) -> str:
    x_labels, results = [], []

    for stat, value in filtered_summary:
        results.append(value)
        x_labels.append(stat if stat != "Standard deviation" else "Std Dev")

    fig = Figure()
    ax = fig.subplots()

    ax.plot(results, 'o')
    ax.grid(True)
    ax.set_xticks(range(len(x_labels)))
    ax.set_xticklabels(x_labels)
    ax.set_title(f"Weather trends: {graph_title}")
    ax.set_ylabel("Temperature (°C)")

    buf = BytesIO()
    fig.savefig(buf, format='png')
    data = base64.b64encode(buf.getbuffer()).decode("ascii")

    return data

def month_number_to_name(month: int) -> str:
    """
    Convert a month number (1-12) to its corresponding name.

    Args:
        month: An integer representing the month (1 for January, 12 for December).

    Returns:
        The name of the month as a string.

    Example:
        >>> month_number_to_name(1)
        'January'
        >>> month_number_to_name(12)
        'December'
    """
    months = ["January", "February", "March", "April", "May", "June",
              "July", "August", "September", "October", "November", "December"]
    return months[month - 1]