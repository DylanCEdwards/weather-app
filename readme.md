# Weather Data App

## Description

An iteratively-written weather app project as part of CS3270's curriculum. The finished project will fetch, process, analyze, and visualize weather data from various sources.

---

## Purpose
Provide utilities to safely read weather data from a csv, wrap the data in a purpose-built dataset class, and compute common summary statistics. The code is organized for clarity, testability, and reuse.

---

## Design & OOP Principles
The package `weather_stats` is organized by single-responsibility 
classes: `WeatherDataLoader` handles CSV I/O, `WeatherDataset` wraps 
a `pandas` DataFrame (stored in a private _data attribute) and offers 
dataset helpers, and `WeatherStats` composes a `WeatherDataset` to compute 
statistics. Constructors inject dependencies, instance methods 
operate on self, and input checks raise explicit exceptions 
for predictable failures. Type hints plus docstrings are used to make 
the API clear and easy to test.</city>

---
## Recent Changes
### Phase 9
- Migrated the entire codebase from command-line interface to a web-based interface using `Flask`, allowing users to interact with the weather data and statistics through a browser.
- Refactored the CLI logic in `ws_helper.py` to be compatible with `Flask` routes.
- Implemented a SQLite database via `SQLAlchemy` to store the user's search history, allowing them to view and revisit previous queries and results.
- Created templates using `Jinja2` for rendering the web pages, including forms for user input and graphs for visualizing results.
- Updated helper functions to return data in formats suitable for web rendering and maintained robust error handling.

### Phase 8
- Migrated data structure framework from `pandas` to `pyspark`, utilizing a virtual cluster for improved scalability and performance on larger datasets.
- Refactored all dataset processing and statistical computation logic from `pandas` DataFrames to `Spark` DataFrames.
- Updated all unit tests to accommodate the new data structure and ensure continued correctness of functionality.
- `WeatherStats` now uses Spark aggregate functions (mean, median, min, max, stddev, mode).
- Added additional error handling for Spark-specific exceptions and edge cases.

### Phase 7
- Added parallel processing to the `temperature_summary` method in WeatherStats to speed up computation of multiple statistics. Each statistic is computed in a separate process using `concurrent.futures.ProcessPoolExecutor`, allowing for efficient use of multiple CPU cores.
- `temperature_summary` in weather_stats/stats.py now parallelizes per-stat work using a ProcessPoolExecutor and a module-level helper (_compute_stat) so worker callables are picklable. It returns an iterator of (stat name, value) pairs.
- `_compute_stat` implemented at module scope to avoid pickling issues for worker functions.
- `run_cli` in `weather_stats/ws_helper.py` remains unchanged and still consumes the (name, value) pairs returned by temperature_summary.

### Phase 6
- Added various filtering capabilities to WeatherDataset, allowing users to create subsets of data by specific time periods.
  - `filter_by_month` - filters dataset to include only rows from a specified month (across all years).
  - `filter_by_year` - filters dataset to include all rows from a specified year.
  - `filter_by_month_and_year` - filters dataset to include only rows from specified month and year.
  - `filter_by_date_range` - filters dataset to include only rows between specified start and end dates (inclusive).
  - `filter_by_season` - filters dataset to include only rows from a specified season (e.g., 'spring', 'summer', 'fall', 'winter') across all years.
- Extracted the majority of CLI logic out of Module1.py to reduce clutter and refactored it via lambda expressions and helper functions.
  - `ask_until_valid` - a dynamic helper function that repeatedly prompts the user for input until a valid response is given, using a provided validation function and error message.
  - `run_cli` - the main function extracted from the main method that orchestrates the command-line interface and facilitates user interaction.
- Utilized `matplotlib` to add a simple visualization feature that allows user to see a visual representation of their temperature statistics summary. 

### Phase 5
- Added automated unit tests using pytest.
- Added doctest examples in selected methods to validate expected outputs directly from docstrings.
- Created a dedicated tests/ directory to separate test logic from application code.

### Phase 4
- Refactored code to use generators & iterators for creating & processing the dataset, improving memory efficiency.
- Implemented a logger to track data loading and processing steps, aiding in debugging and monitoring.

---
## Automated Tests

Automated test suite located in `tests/` exercises dataset loading, dataset helpers, loader behavior, and statistical computations.

- `tests/test_dataset.py`
  - `test_get_data` - verifies `WeatherDataset.get_data()` returns the original DataFrame.
  - `test_get_columns` - ensures `get_columns()` lists all columns.
  - `test_has_column` - checks `has_column()` for existing and missing columns.
  - `test_get_cities` - validates extraction of city identifiers from column names.
  - `test_has_city` - checks `has_city()` for present and missing city identifiers.
  - `test_special_case_de_bilt` - ensures `DE` is normalized to `DE_BILT` per special-case logic.
  - `test_filter_by_month` - verifies `filter_by_month(month)` returns only rows for the specified month (uses DATE in YYYYMMDD form).
  - `test_filter_by_year` - verifies `filter_by_year(year)` returns rows for the specified year.
  - `test_filter_by_month_and_year` - verifies `filter_by_month_and_year(month, year)` filters to that exact month/year.
  - `test_filter_by_date_range` - verifies `filter_by_date_range(start, end)` returns rows between the given ISO dates (inclusive).
  - `test_filter_by_season` - verifies `filter_by_season(season)` returns rows for the specified season (e.g., summer yields June/July/August rows).

- `tests/test_loader.py`
  - `test_load_success` - creates a temporary CSV and asserts `WeatherDataLoader.load()` returns a `WeatherDataset`.
  - `test_load_file_not_found` - verifies loading a nonexistent file raises `FileNotFoundError`.

- `tests/test_stats.py`
  - `test_mean` - validates `WeatherStats.mean()` computation.
  - `test_validate_column` - ensures `_validate_column()` raises `ValueError` for missing columns.
  - `test_median` - validates `median()` computation.
  - `test_min` - validates `min()` computation.
  - `test_max` - validates `max()` computation.
  - `test_std_dev` - validates `std_dev()` computation.
  - `test_range` - validates `range()` calculation using `max()` - `min()`.
  - `test_mode` - validates `mode()` computation.
  - `test_temperature_summary` - confirms `temperature_summary()` yields all expected summary statistics and values.

---

## Project Files
- `Module1.py` – Main Python script
- `weather_stats/loader.py` - Module for loading & processing weather data from CSV
- `weather_stats/stats.py` - Module for calculating statistics on weather data
- `weather_stats/dataset.py` - Module for holding weather data and returning non-numerical data from the set
- `weather_stats/helper.py` - Module for helper functions related to weather data processing and input validation
- `tests/` - Directory containing pytest unit tests
- `weather_app/app.py` - Flask application for web-based interface
- `weather_app/templates/` - Directory containing Jinja2 templates for rendering web pages
- `weather_app/static/` - Directory for static files used in the web app
- `logs/weather.log` - Log file generated by the logger during data loading and processing
- `README.md` – Project documentation
- `WeatherPredictionData/weather_prediction_dataset.csv` – Input data file
- `Module1.html` – Auto-generated documentation created with `pydoc`
- `requirements.txt` – Project dependency manifest

---

## Requirements
- Python 3.x
- `pyspark` - Note: requires a Java runtime (JRE/JDK). Ensure a compatible Java version is installed on host machine.
- `pytest`
- `matplotlib`
- `Flask`
- `SQLAlchemy`
- `Jinja2`