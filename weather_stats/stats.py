"""
Statistical helpers for weather datasets.

Provides the `WeatherStats` class which computes descriptive statistics
for numeric columns in a `WeatherDataset`.
"""
from weather_stats.dataset import WeatherDataset
from typing import Iterator, Optional

import logging
logger = logging.getLogger(__name__)

from pyspark.sql.functions import mean as spark_mean, median as spark_median, min as spark_min, max as spark_max, \
    stddev as spark_stddev, mode as spark_mode
from pyspark.sql import SparkSession, DataFrame
spark = SparkSession.builder.getOrCreate()


class WeatherStats:
    """
    Compute descriptive statistics for a WeatherDataset.

    The class caches the underlying DataFrame for repeated computations.

    Example:
        >>> df = spark.createDataFrame([
        ...     {"DATE": "20200101", "UT_temp_mean": 30},
        ...     {"DATE": "20200102", "UT_temp_mean": 40},
        ...     {"DATE": "20200103", "UT_temp_mean": 50},
        ... ])
        >>> dataset = WeatherDataset(df)
        >>> stats = WeatherStats(dataset)
        >>> stats.mean("UT_temp_mean")
        40.0
    """

    def __init__(self, dataset: WeatherDataset):
        """
        Create a WeatherStats instance.

        Args:
            dataset: The WeatherDataset to compute statistics on.
        """
        self._dataset = dataset
        self._data = dataset.get_data()

    def mean(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the mean of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.

        Returns:
            The mean as a float.
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        mean = df.select(spark_mean(column)).collect()[0][0]
        logger.debug(f"{column}: {mean}")
        return mean

    def median(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the median of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.


        Returns:
            The median as a float.
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        return df.select(spark_median(column)).collect()[0][0]

    def min(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the minimum of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.

        Returns:
            The minimum as a float.
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        return df.select(spark_min(column)).collect()[0][0]

    def max(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the maximum of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.

        Returns:
            The maximum as a float.
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        return df.select(spark_max(column)).collect()[0][0]

    def std_dev(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the standard deviation of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.

        Returns:
            The standard deviation as a float.
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        return df.select(spark_stddev(column)).collect()[0][0]

    def range(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the range of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.

        Returns:
            The range as a float.

        Example:
            >>> df = spark.createDataFrame([
            ...     {"DATE": "20200101", "UT_temp_mean": 30},
            ...     {"DATE": "20200102", "UT_temp_mean": 40},
            ...     {"DATE": "20200103", "UT_temp_mean": 50},
            ... ])
            >>> stats = WeatherStats(WeatherDataset(df))
            >>> stats.range("UT_temp_mean")
            20
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        try:
            return self.max(column, df) - self.min(column, df)
        except (TypeError, ValueError):
            return float("NaN")


    def mode(self, column: str, data: Optional[DataFrame] = None) -> float:
        """
        Compute the mode of a column.

        Args:
            column: Column name.
            data: Optional DataFrame to use for computation. If None, uses the dataset's DataFrame.

        Returns:
            The mode as a float.
        """
        self._validate_column(column, data)
        df = data if data is not None else self._data
        modes = df.select(spark_mode(column)).collect()[0][0]
        if modes is None:
            logger.warning("No mode found for column %s (empty or all-NaN series)", column)
            return float("NaN")
        try:
            return float(modes)
        except (TypeError, ValueError):
            return float("NaN")

    def _validate_column(self, column: str, data: Optional[DataFrame] = None):
        """
        Ensure the requested column exists in the dataset.

        Args:
            column: Column name to validate.

        Raises:
            ValueError: If the column does not exist.
        """
        df = data if data is not None else self._data
        if column not in df.columns:
            logger.error("Column %s does not exist in provided data", column)
            raise ValueError(f"Column '{column}' not found in dataset")

    def temperature_summary(self, city: str, data: Optional[DataFrame] = None) -> Iterator[tuple[str, float]]:
        """
        Produce a temperature summary for a given city.

        Columns follow the pattern `<CITY>_temp_mean`.

        Args:
            city: The city identifier.
            data: Optional DataFrame. If provided, this will be used for all computations.

        Returns:
            Tuples of (statistic name, value).

        Example:
            >>> df = spark.createDataFrame([
            ...     {"DATE": "20200101", "UT_temp_mean": 30},
            ...     {"DATE": "20200102", "UT_temp_mean": 40},
            ...     {"DATE": "20200103", "UT_temp_mean": 50},
            ... ])
            >>> stats = WeatherStats(WeatherDataset(df))
            >>> summary = dict(stats.temperature_summary("UT"))
            >>> summary["Mean"]
            40.0
            >>> summary["Range"]
            20
        """
        base = f"{city}_temp_mean"

        yield "Mean", round(self.mean(base, data), 2)
        yield "Median", round(self.median(base, data), 2)
        yield "Min", round(self.min(base, data), 2)
        yield "Max", round(self.max(base, data), 2)
        yield "Standard deviation", round(self.std_dev(base, data), 2)
        yield "Range", round(self.range(base, data), 2)
        yield "Mode", round(self.mode(base, data), 2)
