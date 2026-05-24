from pyspark import pipelines as dp
from pyspark.sql.functions import col, explode, from_unixtime
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, LongType, IntegerType, ArrayType

# Unity Catalog Volume path where bronze data is stored
volume_path = '/Volumes/youtube_dev/bronze/earthquake_data'

# Schema definitions for GeoJSON structure
properties_schema = StructType([
    StructField("mag", DoubleType()),
    StructField("place", StringType()),
    StructField("time", LongType()),
    StructField("status", StringType()),
    StructField("tsunami", IntegerType()),
    StructField("type", StringType()),
    StructField("url", StringType()),
    StructField("detail", StringType()),
    StructField("felt", IntegerType()),
    StructField("cdi", DoubleType()),
    StructField("mmi", DoubleType()),
    StructField("alert", StringType()),
    StructField("sig", IntegerType()),
    StructField("net", StringType()),
    StructField("code", StringType()),
    StructField("ids", StringType()),
    StructField("sources", StringType()),
    StructField("types", StringType()),
    StructField("nst", IntegerType()),
    StructField("dmin", DoubleType()),
    StructField("rms", DoubleType()),
    StructField("gap", DoubleType()),
    StructField("magType", StringType()),
    StructField("title", StringType())
])

geometry_schema = StructType([
    StructField("coordinates", ArrayType(DoubleType()))
])

feature_schema = StructType([
    StructField("id", StringType()),
    StructField("properties", properties_schema),
    StructField("geometry", geometry_schema)
])

schema = StructType([
    StructField("features", ArrayType(feature_schema))
])

# Step 1: Create temporary view as source for CDC
@dp.temporary_view()
def earthquake_data_source():
    """
    Read GeoJSON files from Volume using Auto Loader (cloudFiles).
    Parse nested structure and flatten to tabular format.
    """
    df = spark.readStream.format("cloudFiles")\
        .option("cloudFiles.format", "json")\
        .schema(schema)\
        .load(volume_path)
    
    # Explode features array to get individual earthquakes
    features = df.select(explode(col("features")).alias("feature"))
    
    # Flatten structure and cast data types
    enriched = features.select(
        col("feature.id").alias("id"),
        col("feature.properties.mag").cast("double").alias("mag"),
        col("feature.properties.place"),
        from_unixtime(col("feature.properties.time") / 1000).cast("timestamp").alias("time"),
        col("feature.properties.status"),
        col("feature.properties.type"),
        col("feature.properties.tsunami").cast("int").alias("tsunami"),
        col("feature.properties.sig").cast("int").alias("sig"),
        col("feature.properties.felt").cast("int").alias("felt"),
        col("feature.properties.cdi").cast("double").alias("cdi"),
        col("feature.properties.mmi").cast("double").alias("mmi"),
        col("feature.properties.alert"),
        col("feature.properties.net"),
        col("feature.properties.code"),
        col("feature.properties.magType"),
        col("feature.properties.nst").cast("int").alias("nst"),
        col("feature.properties.dmin").cast("double").alias("dmin"),
        col("feature.properties.rms").cast("double").alias("rms"),
        col("feature.properties.gap").cast("double").alias("gap"),
        col("feature.geometry.coordinates").getItem(0).cast("double").alias("longitude"),
        col("feature.geometry.coordinates").getItem(1).cast("double").alias("latitude"),
        col("feature.geometry.coordinates").getItem(2).cast("double").alias("depth")
    )
    return enriched

# Step 2: Create target streaming table
dp.create_streaming_table(name="earthquake_data")

# Step 3: Apply Auto CDC to handle updates
dp.create_auto_cdc_flow(
    target="earthquake_data",
    source="earthquake_data_source",
    keys=["id"],  # Primary key for deduplication
    sequence_by="time",  # Use timestamp for ordering updates
    stored_as_scd_type=1,  # Type 1: Keep only latest version
    ignore_null_updates=False
)
