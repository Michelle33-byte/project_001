#Databricks notebook source


#instellingen

from pyspark.sql import functions as F

catalog = "workspace"
schema = "default"
volume = "raw"
bron_bestand = "afspraken_synthetisch.csv"

spark.sql(f"CREATE VOLUME IF NOT EXISTS {catalog}.{schema}.{volume}")


# COMMAND ----------


#data inlezen

pad = f"/Volumes/{catalog}/{schema}/{volume}/{bron_bestand}"
df = spark.read.csv(pad, header=True)

print(df.count())
df.show(5)


# COMMAND ----------


#laadtijd & bronnaam toevoegen

bronze = (df
    .withColumn("_laadtijd", F.current_timestamp())
    .withColumn("_bron", F.lit(bron_bestand)))


# COMMAND ----------


#wegschrijven als Delta-tabel

(bronze.write
    .format("delta")
    .mode("overwrite")
    .saveAsTable(f"{catalog}.{schema}.bronze_afspraken"))

spark.table(f"{catalog}.{schema}.bronze_afspraken").count()