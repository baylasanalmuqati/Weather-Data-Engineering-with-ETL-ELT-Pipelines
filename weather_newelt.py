import pandas as pd
import sqlite3
import great_expectations as ge
from sqlalchemy import create_engine

# STEP 1: Extract Data
sqlite_conn = sqlite3.connect("C:/sqlite3/weather_new.db")
df_legacy = pd.read_sql_query("SELECT * FROM legacy_weather", sqlite_conn)
sqlite_conn.close()

df_current = pd.read_csv("C:/sqlite3/london_weather.csv")

print("Legacy Weather shape:", df_legacy.shape)
print("Current Weather shape:", df_current.shape)

# STEP 2: Validate Data using Great Expectations
ge_legacy = ge.from_pandas(df_legacy)
ge_current = ge.from_pandas(df_current)

# Validation rules for legacy data (from SQLite)
ge_legacy.expect_column_values_to_not_be_null("date")
ge_legacy.expect_column_values_to_be_between("max_temp", -50, 60)
ge_legacy.expect_column_values_to_be_between("min_temp", -60, 50)
ge_legacy.expect_column_values_to_be_between("pressure", 80000, 110000)

# Validation rules for current weather CSV
ge_current.expect_column_values_to_not_be_null("date")
ge_current.expect_column_values_to_be_between("cloud_cover", 0, 100)
ge_current.expect_column_values_to_be_between("mean_temp", -50, 60)
ge_current.expect_column_values_to_be_between("precipitation", 0, 500)
ge_current.expect_column_values_to_be_between("pressure", 80000, 110000)

# Run validation
validation_legacy = ge_legacy.validate()
validation_current = ge_current.validate()

print("\nLegacy Validation Result:", validation_legacy["success"])
print("Current Validation Result:", validation_current["success"])

# STEP 3: Load to PostgreSQL only if both validations pass
if validation_legacy["success"] and validation_current["success"]:
    engine = create_engine("postgresql+psycopg2://postgres:de123@localhost:5432/weather_elt_new")

    df_legacy.to_sql("leg2_weather", engine, if_exists="replace", index=False)
    df_current.to_sql("stage2_weather", engine, if_exists="replace", index=False)

    print("✅ Data successfully loaded into PostgreSQL staging tables.")
else:
    print("❌ Validation failed. Data NOT loaded into PostgreSQL.")
