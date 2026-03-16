import pytest
from weather_stats.stats import WeatherStats
from weather_stats.dataset import WeatherDataset
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").appName("test_stats").getOrCreate()

def sample_dataframe():
    rows = [
        {"DATE": "20200101", "SLC_temp_mean": 30, "SLC_temp_max": 35, "LA_temp_mean": 70, "other_column": 1},
        {"DATE": "20200201", "SLC_temp_mean": 40, "SLC_temp_max": 45, "LA_temp_mean": 75, "other_column": 2},
        {"DATE": "20200601", "SLC_temp_mean": 50, "SLC_temp_max": 40, "LA_temp_mean": 70, "other_column": 1},
    ]
    return WeatherDataset(spark.createDataFrame(rows))

def test_mean():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.mean("SLC_temp_mean") == pytest.approx(40.0)

def test_validate_column():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    with pytest.raises(ValueError):
        stats._validate_column("nonexistent_column")


def test_median():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.median("SLC_temp_max") == pytest.approx(40.0)

def test_min():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.min("SLC_temp_mean") == pytest.approx(30.0)

def test_max():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.max("SLC_temp_max") == pytest.approx(45.0)

def test_std_dev():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.std_dev("SLC_temp_mean") == pytest.approx(10.0)

def test_range():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.range("LA_temp_mean") == pytest.approx(5.0)

def test_mode():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    assert stats.mode("LA_temp_mean") == pytest.approx(70.0)

def test_temperature_summary():
    ds = sample_dataframe()
    stats = WeatherStats(ds)

    summary = dict(stats.temperature_summary("SLC"))

    assert summary["Mean"] == pytest.approx(40.0)
    assert summary["Median"] == pytest.approx(40.0)
    assert summary["Min"] == pytest.approx(30.0)
    assert summary["Max"] == pytest.approx(50.0)
    assert summary["Standard deviation"] == pytest.approx(10.0)
    assert summary["Range"] == pytest.approx(20.0)
    # Mode behavior depends on implementation; expecting 30 for SLC here as in original tests
    assert summary["Mode"] == pytest.approx(30.0)
