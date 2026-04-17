import logging
logger = logging.getLogger(__name__)

from pyspark.sql.functions import to_date, col, year, month, lit
from pyspark.sql import SparkSession, DataFrame
spark = SparkSession.builder.getOrCreate()

class WeatherDataset:
    """
    Wrapper around a Spark DataFrame that represents weather data.

    Attributes:
        _data: The underlying DataFrame containing weather data.

    Example:
        >>> df = spark.createDataFrame([
        ...     {"DATE": "20200101", "UT_temp_mean": 30},
        ...     {"DATE": "20200102", "UT_temp_mean": 40},
        ... ])
        >>> dataset = WeatherDataset(df)
        >>> dataset.get_column_names()
        ['DATE', 'UT_temp_mean']
        >>> dataset.has_city("UT")
        True
    """

    def __init__(self, data: DataFrame):
        """
        Initialize a WeatherDataset.

        Args:
            data: A DataFrame containing weather measurements.
        """
        self._data = data
        self._data = self._data.withColumn("DATE", to_date(col("DATE"), "yyyyMMdd"))
        self._cities = self.get_cities()
        logger.info("Detected cities: %s", self.get_cities())

    def __iter__(self):
        for city in self._cities:
            yield city

    def get_data(self) -> DataFrame:
        """
        Return the underlying DataFrame.

        Returns:
            The stored DataFrame.
        """
        return self._data

    def get_column_names(self) -> list[str]:
        """
        Return a list of column names present in the dataset.

        Returns:
            A list of column name strings.
        """
        return list(self._data.columns)

    def has_column(self, column: str) -> bool:
        """
        Check whether a column exists in the dataset.

        Args:
            column: Name of the column to check.

        Returns:
            True if the column exists, False otherwise.

        Example:
            >>> df = spark.createDataFrame([{"DATE": "20200101", "UT_temp_mean": 30}])
            >>> dataset = WeatherDataset(df)
            >>> dataset.has_column("UT_temp_mean")
            True
            >>> dataset.has_column("CA_temp_mean")
            False
        """
        return column in self._data.columns

    def get_cities(self) -> list[str]:
        """
        Extract unique city names from the dataset based on column naming.

        The dataset columns use a naming convention such as
        `<CITY>_temp_mean`. This method extracts the `<CITY>`
        portion (before the first underscore) and returns the
        unique list of cities.

        Returns:
            A list of unique city identifiers (strings).

        Example:
            >>> df = spark.createDataFrame([
            ...     {"DATE": "20200101", "UT_temp_mean": 30, "CA_temp_mean": 60}
            ... ])
            >>> dataset = WeatherDataset(df)
            >>> sorted(dataset.get_cities())
            ['CA', 'UT']
        """
        cols = [c for c in self._data.columns if "_" in c]
        cities = list(dict.fromkeys([c.split("_", 1)[0] for c in cols]))
        for i, name in enumerate(cities):
            # Special case since this is the only city name with two words.
            # Prevents second half from being cut off.
            if name == "DE":
                cities[i] = "DE_BILT"
        return cities

    def has_city(self, city_name) -> bool:
        """
        Check whether a given city identifier is present in the dataset.

        Args:
            city_name: The city identifier to check (for example ``'UT'`` or ``'DE_BILT'``).

        Returns:
            True if the city is present in the dataset's detected cities, False otherwise.

        Example:
            >>> df = spark.createDataFrame([
            ...     {"DATE": "20200101", "UT_temp_mean": 30, "DE_temp_mean": 40}
            ... ])
            >>> dataset = WeatherDataset(df)
            >>> dataset.has_city("UT")
            True
            >>> dataset.has_city("NO_SUCH_CITY")
            False
        """
        return city_name in self._cities

    def filter_by_month(self, month_num: int) -> DataFrame:
        """
        Filter the dataset to include only rows from a specific month across all years.

        Args:
            month_num: The month to filter by (1-12).

        Returns:
            A new DataFrame containing only rows from the specified month.
        """
        return self._data.filter(month(col("DATE")) == month_num)

    def filter_by_year(self, year_num: int) -> DataFrame:
        """
        Filter the dataset to include only rows from a specific year.

        Args:
            year_num: The year to filter by: 2000-2010 (exclusive).
        Returns:
            A new DataFrame containing only rows from the specified year.
        """
        return self._data.filter(year(col("DATE")) == year_num)

    def filter_by_month_and_year(self, month_num: int, year_num: int) -> DataFrame:
        """
        Filter the dataset to include only rows from a specific month and year.

        Args:
            month_num: The month to filter by (1-12).
            year_num: The year to filter by: 2000-2010 (exclusive).

        Returns:
            A new DataFrame containing only rows from the specified month and year.
        """
        return self._data.filter((month(col("DATE")) == month_num) & (year(col("DATE")) == year_num))

    def filter_by_date_range(self, start_date: str, end_date: str) -> DataFrame:
        """
        Filter the dataset to include only rows within a specific date range.

        Args:
            start_date: The start date of the range (inclusive) in 'YYYY-MM-DD' format.
            end_date: The end date of the range (inclusive) in 'YYYY-MM-DD' format.

        Returns:
            A new DataFrame containing only rows within the specified date range.
        """
        return self._data.filter(col("DATE").between(lit(start_date), lit(end_date)))

    def filter_by_season(self, season: str) -> DataFrame:
        """
        Filter the dataset to include only rows from a specific season.

        Seasons are defined as follows:
            - Spring: March 1 to May 31
            - Summer: June 1 to August 31
            - Fall: September 1 to November 30
            - Winter: December 1 to February 28/29

        Args:
            season: The season to filter by ('spring', 'summer', 'fall', 'winter').

        Returns:
            A new DataFrame containing only rows from the specified season.
        """
        season = season.lower()
        m = month(col("DATE"))
        if season == 'spring':
            return self._data.filter(filter(m >= 3), filter(m >= 5))
        elif season == 'summer':
            return self._data.filter(filter(m >= 6), filter(m >= 8))
        elif season == 'fall':
            return self._data.filter(filter(m >= 9), filter(m >= 11))
        elif season == 'winter':
            return self._data.filter(filter(m >= 12), filter(m >= 2))
        else:
            raise ValueError("Invalid season. Must be one of: 'spring', 'summer', 'fall', 'winter'.")

