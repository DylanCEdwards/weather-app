"""
Filename: Module1.py
Author: Dylan Edwards
Date: 03/13/2026
Version: Phase 8
Description: This script loads weather prediction data from a CSV file and stores it
in Python data structures via pyspark. Documentation is done through docstrings
to be used with pydoc. Demonstrates familiarity with modularity, iterators, error
handling, testing, logging, threading, data visualization, and cluster parallelism.
"""

from weather_stats.loader import WeatherDataLoader
from weather_stats.stats import WeatherStats
from weather_stats.ws_helper import run_cli

import logging
logging.basicConfig(filename='logs/weather.log', level=logging.DEBUG,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logging.getLogger("matplotlib.font_manager").setLevel(logging.WARNING)
logging.getLogger("py4j").setLevel(logging.WARNING)
logging.getLogger("py4j.clientserver").setLevel(logging.WARNING)
logging.getLogger("py4j.java_gateway").setLevel(logging.WARNING)
logging.getLogger("py4j.java_collector").setLevel(logging.WARNING)
logging.getLogger("py4j.protocol").setLevel(logging.WARNING)
logging.getLogger("py4j.clientserver").propagate = False

from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("WeatherApp").master("local[*]").getOrCreate()

def main():
    """
    Main entry point for the script.

    Loads the CSV dataset, presents available cities, and prompts the
    user to request a temperature summary until they quit.
    """
    logging.debug("Program started")
    wd_file_name = "WeatherPredictionData/weather_prediction_dataset.csv"
    loader = WeatherDataLoader(wd_file_name)
    dataset = loader.load()
    stats = WeatherStats(dataset)

    try:
        run_cli(dataset, stats)
    except KeyboardInterrupt:
        logging.info("Program interrupted by user")
        print("\nExiting...")

    spark.stop()

if __name__ == '__main__':
    main()