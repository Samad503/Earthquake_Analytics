# Global Earthquake Analytics Platform

A production-ready data engineering pipeline on Databricks that ingests real-time earthquake data from USGS, processes it through a multi-layer architecture, and presents insights via an interactive dashboard.

## 🏗️ Architecture

```
USGS API → Bronze Layer (Raw Data) → Silver Layer (Cleaned & Enriched) → Dashboard Analytics
```

### Components

1. **Bronze Layer (Data Ingestion)**
   - Source: USGS Earthquake API (GeoJSON format)
   - Storage: Unity Catalog Volume (`/Volumes/youtube_dev/bronze/earthquake_data`)
   - Frequency: Hourly automated ingestion
   - Notebook: `notebooks/Ingestion_bronze.py`

2. **Silver Layer (Data Transformation)**
   - Technology: Lakeflow Spark Declarative Pipelines (formerly DLT)
   - Features: Auto CDC, schema enforcement, streaming transformations
   - Target: `youtube_dev.silver.earthquake_data`
   - Pipeline: `pipelines/cleaned_earthquake_data.py`

3. **Analytics Dashboard**
   - Platform: Lakeview Dashboard
   - Widgets: 14 interactive visualizations
   - Enhanced Dataset: Advanced SQL transformations with risk classifications
   - Query: `dashboard/dataset_query.sql`

## 📊 Key Features

### Data Processing
- **Real-time streaming**: Auto Loader + Auto CDC for change data capture
- **Schema validation**: Strongly typed schema with proper data types
- **Geospatial analysis**: Coordinates extraction (longitude, latitude, depth)
- **Time conversion**: Unix epoch timestamps → human-readable dates

### Risk Assessment
- **Magnitude classification**: Micro, Minor, Light, Moderate, Strong, Major, Great
- **Depth classification**: Shallow (0-70km), Intermediate (70-300km), Deep (>300km)
- **Risk levels**: High Risk, Moderate Risk, Low Risk, Minimal Risk
  - **Production Fix Applied**: Risk classification now considers both magnitude AND depth
  - Shallow earthquakes (≤70km) pose greater danger than deep ones

### Geographic Intelligence
- **Region detection**: Alaska, California, Hawaii, Japan, Mexico, Chile, Indonesia, Philippines, New Zealand, Pacific/Atlantic Oceans
- **Alert priority mapping**: Red (1) → Orange (2) → Yellow (3) → Green (4)
- **Tsunami risk flagging**: Identifies potential tsunami events

## 🚀 Deployment

### Prerequisites
- Databricks workspace with Unity Catalog enabled
- Serverless compute or all-purpose cluster
- Catalog: `youtube_dev` with schemas `bronze` and `silver`
- Volume: `/Volumes/youtube_dev/bronze/earthquake_data`

### Job Configuration
**Job Name**: New Job 2026-05-23 16:21:02  
**Job ID**: 466079804322243  
**Schedule**: Hourly (every 1 hour)  
**Run As**: Owner (embedded credentials)

**Task Dependencies**:
```
Bronze_injestion (Notebook)
    ↓
Bronxe_Silver_Pipeline (Lakeflow Pipeline)
    ↓
Global_EarthQuake_Dashboard (Dashboard Refresh)
```

### Setup Steps

1. **Import to Databricks**
   ```bash
   # Clone this repository
   git clone <your-repo-url>
   
   # Upload to Databricks workspace
   databricks workspace import-dir ./earthquake_analytics_github /Workspace/earthquake_project
   ```

2. **Create Unity Catalog Resources**
   ```sql
   CREATE CATALOG IF NOT EXISTS youtube_dev;
   CREATE SCHEMA IF NOT EXISTS youtube_dev.bronze;
   CREATE SCHEMA IF NOT EXISTS youtube_dev.silver;
   USE youtube_dev.bronze;
   CREATE VOLUME IF NOT EXISTS earthquake_data;
   ```

3. **Create HTTP Connection**
   ```sql
   CREATE CONNECTION IF NOT EXISTS my_http_connection
   TYPE HTTP
   OPTIONS (
     host = 'https://earthquake.usgs.gov',
     base_path = '/earthquakes/feed/v1.0/',
     bearer_token = 'na'
   );
   ```

4. **Deploy Pipeline**
   - Import `pipelines/cleaned_earthquake_data.py`
   - Create Lakeflow Spark Declarative Pipeline with:
     - Target catalog: `youtube_dev`
     - Target schema: `silver`
     - Libraries: Glob pattern matching transformation files
     - Channel: Current
     - Photon: Enabled
     - Serverless: Enabled

5. **Create Dashboard**
   - Import dataset query from `dashboard/dataset_query.sql`
   - Create Lakeview dashboard
   - Configure widgets per `dashboard/dashboard_config.json`

6. **Deploy Job**
   - Create multi-task job using `job_config.json`
   - Link notebook, pipeline, and dashboard tasks
   - Set schedule to hourly
   - Enable queue and performance optimization

## 📈 Dashboard Widgets

1. **Total Earthquakes** - Counter showing total events
2. **Average Magnitude** - Mean magnitude across all events
3. **Maximum Magnitude** - Highest magnitude recorded
4. **Moderate Risk Events** - Count of mag ≥5.0 & shallow depth
5. **Earthquake Distribution by Magnitude Class** - Bar chart
6. **Depth Classification** - Bar chart showing depth ranges
7. **Global Earthquake Distribution** - Symbol map (lat/long)
8. **Earthquakes Over Time** - Line chart time series
9. **Depth vs Magnitude** - Scatter plot colored by risk level
10. **Risk Level Distribution** - Pie chart
11. **Top 10 Regions** - Bar chart of most active areas
12. **Alert Level Distribution** - Bar chart (green/yellow/orange/red)
13. **Average Magnitude by Region** - Comparative bar chart
14. **High Significance Events** - Counter (sig ≥ 600)
15. **Felt Events** - Counter (felt > 0)

## 🔧 Production Fixes Applied

### Previous Issues Resolved
1. ✅ **Schema mismatch** - Fixed product_id cast in gross price processing
2. ✅ **Merge expression typo** - Corrected "source price_inr" → "source.price_inr"
3. ✅ **Invalid HTTP options** - Removed PORT, used lowercase base_path
4. ✅ **Volume path error** - Changed directory path to file path with timestamp
5. ✅ **Missing file extension** - Added .py to DLT transformation file
6. ✅ **Data type mismatches** - Cast mag, depth, cdi, mmi, dmin, rms, gap to DoubleType
7. ✅ **Timestamp conversion** - Unix epoch / 1000 → timestamp

### Current Production Status
- ✅ Risk classification includes depth constraint for Low Risk
- ✅ Boundary operators consistent across classifications
- ✅ Dashboard published with embedded credentials
- ✅ All geologically meaningful metrics retained
- ✅ Non-meaningful temporal patterns removed (day/hour widgets deleted)

## 📝 Data Schema

### Bronze Layer (Raw GeoJSON)
- Format: GeoJSON with features array
- Schema: Nested structure with properties and geometry

### Silver Layer (Cleaned)
| Column | Type | Description |
|--------|------|-------------|
| id | string | Unique earthquake identifier |
| mag | double | Magnitude |
| place | string | Location description |
| time | timestamp | Event timestamp |
| tsunami | int | Tsunami flag (0/1) |
| sig | int | Significance score |
| felt | int | Number of reports |
| alert | string | Alert level (green/yellow/orange/red) |
| longitude | double | Longitude coordinate |
| latitude | double | Latitude coordinate |
| depth | double | Depth in kilometers |

### Enhanced Dataset (Dashboard)
Includes all silver columns plus:
- `magnitude_class`, `magnitude_order`
- `depth_class`, `depth_order`
- `risk_level`, `risk_order`
- `region`, `event_date`, `event_hour`
- `tsunami_risk`, `depth_km`, `alert_priority`

## 🔗 API Source
- **USGS Earthquake Catalog**: https://earthquake.usgs.gov/earthquakes/feed/v1.0/
- **Endpoint**: `summary/all_day.geojson`
- **Update Frequency**: Real-time (API updates every minute, we ingest hourly)

## 📄 License
This project uses public data from the United States Geological Survey (USGS).

## 👤 Author
**Samad Khan** - samadkhan2990@gmail.com

## 🤝 Contributing
Contributions, issues, and feature requests are welcome!

## ⭐ Show Your Support
Give a ⭐️ if this project helped you learn data engineering on Databricks!
