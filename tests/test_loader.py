import pandas as pd
import pytest
from weather_stats.loader import WeatherDataLoader
from weather_stats.dataset import WeatherDataset
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").appName("test_loader").getOrCreate()


def test_load_success(tmp_path):
    """
    Ensure that a valid CSV file is loaded and wrapped
    in a WeatherDataset.
    """
    # Create a temporary CSV file using pandas for convenience
    file_path = tmp_path / "sample.csv"
    df = pd.DataFrame({
        "date": ["2024-01-01", "2024-01-02"],
        "temperature": [30, 40]
    })
    df.to_csv(file_path, index=False)

    # Load using WeatherDataLoader
    loader = WeatherDataLoader(str(file_path))
    dataset = loader.load()

    # Assertions
    assert isinstance(dataset, WeatherDataset)

    # Validate Spark DataFrame row count and column count
    out = dataset.get_data()
    assert out.count() == 2
    assert len(out.columns) == 2


def test_load_file_not_found():
    """
    Ensure that loading a nonexistent file raises an exception.
    """
    loader = WeatherDataLoader("does_not_exist.csv")

    with pytest.raises(Exception):
        loader.load()