# Databricks notebook source


#instellingen

from pyspark.sql import functions as F

catalog = "workspace"
schema = "default"
bronze_tabel = f"{catalog}.{schema}.bronze_afspraken"
silver_tabel = f"{catalog}.{schema}.silver_afspraken"
afgekeurd_tabel = f"{catalog}.{schema}.silver_afspraken_afgekeurd"


# COMMAND ----------


#bronze lezen

bronze = spark.table(bronze_tabel)
print(bronze.count())
bronze.printSchema()


# COMMAND ----------


#datatypes goedzetten

getypeerd = (bronze
    .withColumn("afspraak_id", F.col("afspraak_id").cast("int"))
    .withColumn("datum", F.to_date("datum", "yyyy-MM-dd"))
    .withColumn("duur_minuten", F.col("duur_minuten").cast("double").cast("int")))

getypeerd.printSchema()


# COMMAND ----------


#ontdubbelen

uniek = getypeerd.dropDuplicates(["afspraak_id"])
print(getypeerd.count(), "->", uniek.count())


# COMMAND ----------


#geldig & afgekeurd splitsen

geldig = F.col("duur_minuten").isNotNull() & (F.col("duur_minuten") > 0)

silver = uniek.filter(geldig)
afgekeurd = (uniek.filter(~geldig)
    .withColumn("reden", F.lit("duur ontbreekt of is niet positief")))


# COMMAND ----------


#controles voor het wegschrijven

n_totaal = uniek.count()
n_silver = silver.count()
n_afgekeurd = afgekeurd.count()
print(n_totaal, n_silver, n_afgekeurd)

assert n_silver + n_afgekeurd == n_totaal, "Aantallen kloppen niet"
assert silver.select("afspraak_id").distinct().count() == n_silver, "afspraak_id is niet uniek"
assert silver.filter(F.col("datum").isNull() | F.col("locatie").isNull()).count() == 0, "Verplichte velden zijn leeg"


# COMMAND ----------


#wegschrijven

(silver.write.format("delta").mode("overwrite").saveAsTable(silver_tabel))
(afgekeurd.write.format("delta").mode("overwrite").saveAsTable(afgekeurd_tabel))

spark.table(silver_tabel).show(5)