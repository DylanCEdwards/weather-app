"""
Functions and classes to load weather data from CSV files.

Provides a simple `WeatherDataLoader` class that reads a CSV file with
Spark and wraps the result in a `WeatherDataset`.
"""
from weather_stats.dataset import WeatherDataset

import logging
logger = logging.getLogger(__name__)

from pyspark.sql import SparkSession
spark = SparkSession.builder.getOrCreate()

class WeatherDataLoader:
    """
    Loader class responsible for reading CSV weather data and returning
    a `WeatherDataset`.

    Example:
        >>> loader = WeatherDataLoader("WeatherPredictionData/weather_prediction_dataset.csv")
        >>> dataset = loader.load()
        >>> isinstance(dataset, WeatherDataset)
        True
    """

    def __init__(self, file_path: str):
        """
        Initialize the loader.

        Args:
            file_path: Path to the CSV file to load.
        """
        self.file_path = file_path

    def load(self) -> WeatherDataset:
        """
        Read the CSV file and return a `WeatherDataset`.

        Returns:
            A WeatherDataset containing the loaded data.

        Raises:
            FileNotFoundError: If the file does not exist.

        Example:
            >>> from pathlib import Path
            >>> csv = Path("test_weather.csv")
            >>> _ = csv.write_text("DATE,UT_temp_mean\\n20200101,30\\n20200102,40\\n")
            >>> loader = WeatherDataLoader(str(csv))
            >>> dataset = loader.load()
            >>> isinstance(dataset, WeatherDataset)
            True
            >>> csv.unlink()
        """
        logger.debug("Reading CSV %s", self.file_path)
        try:
            data = spark.read.csv(self.file_path, header=True, inferSchema=True)
            try:
                rows = data.count()
                cols = len(data.columns)
                logger.info("Loaded CSV %s (rows=%d, cols=%d)", self.file_path, rows, cols)
            except Exception:
                logger.info("Loaded CSV %s (could not determine row/col counts)", self.file_path)
            return WeatherDataset(data)
        except Exception:
            logger.error("Failed to load CSV %s", self.file_path)
            raise

