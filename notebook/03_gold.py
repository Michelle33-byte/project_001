#Databricks notebook source


#instellingen

from pyspark.sql import functions as F
from pyspark.sql import Window

catalog = "workspace"
schema = "default"
silver_tabel = f"{catalog}.{schema}.silver_afspraken"

def tabel(naam):
    return f"{catalog}.{schema}.{naam}"


# COMMAND ----------


#silver lezen

silver = spark.table(silver_tabel)
print(silver.count())
silver.printSchema()


# COMMAND ----------


#eenvoudige dimensies

def maak_dimensie(df, kolom, sleutel):
    return (df.select(kolom).distinct()
        .withColumn(sleutel, F.row_number().over(Window.orderBy(kolom)))
        .select(sleutel, kolom))

dim_locatie = maak_dimensie(silver, "locatie", "locatie_key")
dim_type_zorg = maak_dimensie(silver, "type_zorg", "type_zorg_key")
dim_medewerker = maak_dimensie(silver, "medewerker_code", "medewerker_key")

dim_locatie.show()


# COMMAND ----------


#datumdimensie

grenzen = silver.agg(F.min("datum").alias("start"), F.max("datum").alias("einde")).first()
jaar_start = grenzen["start"].year
jaar_einde = grenzen["einde"].year

dim_datum = (spark.sql(f"""
        SELECT explode(sequence(DATE'{jaar_start}-01-01', DATE'{jaar_einde}-12-31', INTERVAL 1 DAY)) AS datum""")
    .withColumn("datum_key", F.date_format("datum", "yyyyMMdd").cast("int"))
    .withColumn("jaar", F.year("datum"))
    .withColumn("kwartaal", F.quarter("datum"))
    .withColumn("maand", F.month("datum"))
    .withColumn("weeknummer", F.weekofyear("datum"))
    .withColumn("weekdag_nr", F.dayofweek("datum"))
    .withColumn("is_weekend", F.dayofweek("datum").isin(1, 7))
    .select("datum_key", "datum", "jaar", "kwartaal", "maand", "weeknummer", "weekdag_nr", "is_weekend"))

dim_datum.show(5)


# COMMAND ----------


#feitentabel

fact = (silver
    .join(dim_locatie, "locatie")
    .join(dim_type_zorg, "type_zorg")
    .join(dim_medewerker, "medewerker_code")
    .withColumn("datum_key", F.date_format("datum", "yyyyMMdd").cast("int"))
    .select("afspraak_id", "datum_key", "locatie_key", "type_zorg_key",
            "medewerker_key", "duur_minuten"))


# COMMAND ----------


#controles

n_silver = silver.count()
n_fact = fact.count()
print(n_silver, n_fact)

assert n_fact == n_silver, "Joins hebben rijen verloren of verdubbeld"
assert fact.select("afspraak_id").distinct().count() == n_fact, "afspraak_id niet uniek"

sleutels = [("locatie_key", dim_locatie), ("type_zorg_key", dim_type_zorg),
            ("medewerker_key", dim_medewerker), ("datum_key", dim_datum)]
for sleutel, dim in sleutels:
    zonder = fact.join(dim.select(sleutel), sleutel, "left_anti").count()
    assert zonder == 0, f"{sleutel}: afspraken zonder bijbehorende dimensierij"


# COMMAND ----------


#wegschrijven

tabellen = {
    "gold_dim_datum": dim_datum,
    "gold_dim_locatie": dim_locatie,
    "gold_dim_type_zorg": dim_type_zorg,
    "gold_dim_medewerker": dim_medewerker,
    "gold_fact_afspraak": fact,
}

for naam, df in tabellen.items():
    df.write.format("delta").mode("overwrite").saveAsTable(tabel(naam))
    print("geschreven:", naam)


# COMMAND ----------


#bewijzen dat het werkt

spark.sql(f"""
    SELECT d.jaar, d.maand, l.locatie,
           COUNT(*) AS aantal_afspraken,
           SUM(f.duur_minuten) AS totaal_minuten
    FROM {tabel('gold_fact_afspraak')} f
    JOIN {tabel('gold_dim_datum')} d ON f.datum_key = d.datum_key
    JOIN {tabel('gold_dim_locatie')} l ON f.locatie_key = l.locatie_key
    GROUP BY d.jaar, d.maand, l.locatie
    ORDER BY d.jaar, d.maand, l.locatie
""").show(10)