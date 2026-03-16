import pytest
from weather_stats.dataset import WeatherDataset
from pyspark.sql import SparkSession

# Create a local SparkSession for tests
spark = SparkSession.builder.master("local[1]").appName("test_dataset").getOrCreate()

def sample_dataframe():
    # Include a DATE column (YYYYMMDD) to match real dataset and allow date-based filters
    rows = [
        {"DATE": "20200101", "SLC_temp_mean": 30, "SLC_temp_max": 35, "LA_temp_mean": 60, "other_column": 1},
        {"DATE": "20200201", "SLC_temp_mean": 40, "SLC_temp_max": 45, "LA_temp_mean": 65, "other_column": 2},
        {"DATE": "20200615", "SLC_temp_mean": 50, "SLC_temp_max": 40, "LA_temp_mean": 70, "other_column": 3},
    ]
    return spark.createDataFrame(rows)

def test_get_data():
    df = sample_dataframe()
    dataset = WeatherDataset(df)
    out = dataset.get_data()
    assert out.count() == df.count()
    for col in ["DATE", "SLC_temp_mean", "SLC_temp_max", "LA_temp_mean", "other_column"]:
        assert col in out.columns

def test_get_columns():
    df = sample_dataframe()
    dataset = WeatherDataset(df)

    columns = dataset.get_column_names()

    assert "SLC_temp_mean" in columns
    assert "LA_temp_mean" in columns
    assert "DATE" in columns

def test_has_column():
    df = sample_dataframe()
    dataset = WeatherDataset(df)

    assert dataset.has_column("SLC_temp_mean") is True
    assert dataset.has_column("nonexistent_column") is False

def test_get_cities():
    df = sample_dataframe()
    dataset = WeatherDataset(df)

    cities = dataset.get_cities()

    assert "SLC" in cities
    assert "LA" in cities

def test_has_city():
    df = sample_dataframe()
    dataset = WeatherDataset(df)

    assert dataset.has_city("SLC") is True
    assert dataset.has_city("NYC") is False

def test_special_case_de_bilt():
    df = spark.createDataFrame([
        {"DATE": "20200101", "DE_temp_mean": 10, "UT_temp_mean": 30},
        {"DATE": "20200201", "DE_temp_mean": 12, "UT_temp_mean": 40},
    ])

    dataset = WeatherDataset(df)
    cities = dataset.get_cities()

    assert "DE_BILT" in cities
    assert "DE" not in cities

def test_filter_by_month():
    df = sample_dataframe()
    dataset = WeatherDataset(df)
    jan = dataset.filter_by_month(1)
    assert jan.count() == 1
    months = [row[0] for row in jan.selectExpr("month(DATE)").collect()]
    assert all(m == 1 for m in months)

def test_filter_by_year():
    df = sample_dataframe()
    dataset = WeatherDataset(df)
    y2020 = dataset.filter_by_year(2020)
    assert y2020.count() == df.count()

def test_filter_by_month_and_year():
    df = sample_dataframe()
    dataset = WeatherDataset(df)
    res = dataset.filter_by_month_and_year(6, 2020)
    assert res.count() == 1
    assert res.collect()[0]["SLC_temp_mean"] == 50

def test_filter_by_date_range():
    df = sample_dataframe()
    dataset = WeatherDataset(df)
    rng = dataset.filter_by_date_range("2020-01-01", "2020-03-01")
    # should include rows in Jan and Feb
    assert rng.count() == 2

def test_filter_by_season_summer():
    df = sample_dataframe()
    dataset = WeatherDataset(df)
    summer = dataset.filter_by_season("summer")
    # only the June row should be summer in our sample
    assert summer.count() == 1
