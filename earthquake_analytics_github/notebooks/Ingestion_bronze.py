# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze Layer: Earthquake Data Ingestion
# MAGIC 
# MAGIC This notebook ingests real-time earthquake data from USGS API and stores it in a Unity Catalog Volume.
# MAGIC 
# MAGIC **Data Source**: USGS Earthquake Catalog API
# MAGIC **Endpoint**: https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson
# MAGIC **Storage**: Unity Catalog Volume at `/Volumes/youtube_dev/bronze/earthquake_data`
# MAGIC **Schedule**: Runs hourly as part of the ETL job

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Create HTTP connection to USGS API
# MAGIC CREATE CONNECTION IF NOT EXISTS my_http_connection
# MAGIC TYPE HTTP
# MAGIC OPTIONS (
# MAGIC   host = 'https://earthquake.usgs.gov',
# MAGIC   base_path = '/earthquakes/feed/v1.0/',
# MAGIC   bearer_token = 'na'
# MAGIC );

# COMMAND ----------

from databricks.sdk import WorkspaceClient

# Get connection configuration
w = WorkspaceClient()
connection = w.connections.get("my_http_connection")
base_url = f"{connection.options['host']}{connection.options['base_path']}"

import requests
import json

# COMMAND ----------

# Create widget for catalog parameter
dbutils.widgets.text("catalog_name", "youtube_dev", "Catalog Name")
catalog_name = dbutils.widgets.get("catalog_name")

# COMMAND ----------

# Create Unity Catalog resources if they don't exist
spark.sql(f"USE CATALOG {catalog_name}")
spark.sql("USE SCHEMA bronze")
spark.sql("CREATE VOLUME IF NOT EXISTS earthquake_data")

# COMMAND ----------

import datetime

# API endpoint for all earthquakes in the last day
endpoint = "summary/all_day.geojson"
url = f"{base_url}{endpoint}"

# Fetch data from USGS API
response = requests.get(url)
if response.status_code != 200:
    raise Exception(f"Error: {response.status_code} - {response.text}")
else:
    data = response.json()
    current_date = datetime.datetime.now().strftime("%Y%m%d")
    
    # Save to Volume with timestamp
    file_path = f"/Volumes/youtube_dev/bronze/earthquake_data/all_day.geojson_{current_date}"
    dbutils.fs.put(file_path, json.dumps(data), overwrite=True)
    print(f"✅ Data successfully ingested to {file_path}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC Data is now available in the Bronze layer. The Lakeflow Spark Declarative Pipeline will:
# MAGIC 1. Stream data from the Volume using Auto Loader
# MAGIC 2. Parse GeoJSON structure
# MAGIC 3. Apply schema transformations
# MAGIC 4. Write to Silver layer with Auto CDC
