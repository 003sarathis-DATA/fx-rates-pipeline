# the tools we need
import json
from pyspark.sql import SparkSession
import pyspark.sql.functions as F

# open the door to Spark, and ask it to download the PostgreSQL connector (JDBC driver)
spark = (SparkSession.builder
         .appName("weekly_rates")
         .config("spark.jars.packages", "org.postgresql:postgresql:42.7.4")
         .getOrCreate())

# read the raw file you saved in Step 2 (inside Docker, your folder is called /work)
with open("/work/raw_rates.json") as f:
    data = json.load(f)

# flatten: one row per date and currency
rows = []
for date, rates in data["rates"].items():
    for currency, rate in rates.items():
        rows.append((date, currency, rate))

# make a Spark table, and turn the date text into a real date
fx = spark.createDataFrame(rows, ["date", "currency", "rate"])
fx = fx.withColumn("date", F.to_date(F.col("date")))

# add the Monday of each week
fx = fx.withColumn("week_start", F.to_date(F.date_trunc("week", F.col("date"))))

# weekly average and number of days, per currency
weekly = fx.groupBy("week_start", "currency").agg(
    F.round(F.avg("rate"), 4).alias("avg_rate"),
    F.count("*").alias("days")
)

# show the result
weekly.orderBy("week_start", "currency").show()

# send the weekly table into PostgreSQL
(weekly.write
    .format("jdbc")
    .option("url", "jdbc:postgresql://rates-db:5432/rates")
    .option("dbtable", "weekly_rates")
    .option("user", "postgres")
    .option("password", "postgres")
    .option("driver", "org.postgresql.Driver")
    .option("truncate", "true")
    .mode("overwrite")
    .save())

print("loaded into PostgreSQL")

# close the door
spark.stop()