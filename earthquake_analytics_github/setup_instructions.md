# Setup Instructions

## Prerequisites Checklist
- [ ] Databricks workspace with Unity Catalog enabled
- [ ] Serverless compute or all-purpose cluster (DBR 13.3+)
- [ ] Git repository for version control
- [ ] Basic knowledge of Databricks, SQL, and PySpark

## Step-by-Step Deployment

### 1. Clone Repository
```bash
git clone <your-repository-url>
cd earthquake_analytics_github
```

### 2. Upload to Databricks Workspace
Using Databricks CLI:
```bash
# Install Databricks CLI
pip install databricks-cli

# Configure authentication
databricks configure --token

# Upload project files
databricks workspace import-dir . /Workspace/earthquake_project
```

Or manually via UI:
1. Go to Workspace in Databricks UI
2. Create folder: `/Workspace/earthquake_project`
3. Upload all files maintaining directory structure

### 3. Create Unity Catalog Resources
```sql
-- Create catalog
CREATE CATALOG IF NOT EXISTS youtube_dev
COMMENT 'Earthquake analytics data catalog';

-- Create schemas
CREATE SCHEMA IF NOT EXISTS youtube_dev.bronze
COMMENT 'Raw data from USGS API';

CREATE SCHEMA IF NOT EXISTS youtube_dev.silver
COMMENT 'Cleaned and enriched earthquake data';

-- Create volume for bronze storage
USE youtube_dev.bronze;
CREATE VOLUME IF NOT EXISTS earthquake_data
COMMENT 'Storage for raw GeoJSON files from USGS';
```

### 4. Create HTTP Connection
```sql
CREATE CONNECTION IF NOT EXISTS my_http_connection
TYPE HTTP
OPTIONS (
  host = 'https://earthquake.usgs.gov',
  base_path = '/earthquakes/feed/v1.0/',
  bearer_token = 'na'
);

-- Verify connection
DESCRIBE CONNECTION my_http_connection;
```

### 5. Create Lakeflow Spark Declarative Pipeline
1. Navigate to **Workflows** → **Spark Declarative Pipelines**
2. Click **Create Pipeline**
3. Configure:
   - **Name**: Bronze_Silver_Earthquake_Pipeline
   - **Product Edition**: Advanced (for Auto CDC)
   - **Storage**: 
     - Catalog: `youtube_dev`
     - Schema: `silver`
   - **Source Code**: 
     - Path: `/Workspace/earthquake_project/pipelines/`
     - Library type: Glob pattern (`**`)
   - **Compute**: 
     - Serverless: Enabled
     - Photon: Enabled
     - Channel: Current
4. Click **Create**
5. Note the **Pipeline ID** for job configuration

### 6. Create Lakeview Dashboard
1. Navigate to **Dashboards** → **Create Dashboard**
2. Name: "Global Earthquake Analytics Dashboard"
3. Add dataset:
   - Click **Add** → **Dataset** → **SQL**
   - Catalog: `youtube_dev`, Schema: `silver`
   - Copy SQL from `dashboard/dataset_query.sql`
   - Name: "Earthquake Analytics Enhanced"
4. Create widgets following `dashboard/dashboard_config.json`
5. Publish dashboard
6. Note the **Dashboard ID** (UUID in URL)

### 7. Create Multi-Task Job
1. Navigate to **Workflows** → **Jobs** → **Create Job**
2. Job Name: "Global_Earthquake_Analytics_Job"
3. Add Task 1:
   - **Task Name**: Bronze_injestion
   - **Type**: Notebook
   - **Path**: `/Workspace/earthquake_project/notebooks/Ingestion_bronze`
   - **Parameters**: `catalog_name = youtube_dev`
   - **Compute**: Serverless or cluster
4. Add Task 2:
   - **Task Name**: Bronxe_Silver_Pipeline
   - **Type**: Pipeline
   - **Pipeline**: Select your pipeline (created in Step 5)
   - **Depends On**: Bronze_injestion
5. Add Task 3:
   - **Task Name**: Global_EarthQuake_Dashboard
   - **Type**: Dashboard
   - **Dashboard**: Select your dashboard (created in Step 6)
   - **Warehouse**: Select SQL Warehouse
   - **Depends On**: Bronxe_Silver_Pipeline
6. Configure schedule:
   - **Trigger**: Scheduled
   - **Schedule**: Every 1 hour
7. Configure settings:
   - **Max Concurrent Runs**: 1
   - **Queue**: Enabled
   - **Performance Target**: Performance Optimized
8. Click **Create**

### 8. Initial Test Run
```bash
# Trigger manual run via CLI
databricks jobs run-now --job-id <your-job-id>

# Or via UI: Click "Run Now" button in job page
```

Monitor the run:
1. Check each task completes successfully
2. Verify data in bronze volume: `/Volumes/youtube_dev/bronze/earthquake_data`
3. Verify table created: `youtube_dev.silver.earthquake_data`
4. Check dashboard refreshes with data

### 9. Validation Queries
```sql
-- Check bronze data
SELECT COUNT(*) as file_count 
FROM dbfs.`/Volumes/youtube_dev/bronze/earthquake_data/`;

-- Check silver data
SELECT 
  COUNT(*) as total_events,
  MAX(mag) as max_magnitude,
  MIN(time) as earliest_event,
  MAX(time) as latest_event
FROM youtube_dev.silver.earthquake_data;

-- Verify risk classification fix
SELECT 
  risk_level,
  COUNT(*) as event_count,
  MIN(depth) as min_depth,
  MAX(depth) as max_depth,
  AVG(mag) as avg_magnitude
FROM youtube_dev.silver.earthquake_data
GROUP BY risk_level
ORDER BY risk_order;

-- Expected: Low Risk should only have depth <= 70km
```

### 10. Enable Monitoring (Optional)
1. Add email notifications to job:
   ```json
   "email_notifications": {
     "on_failure": ["your-email@example.com"],
     "on_success": ["your-email@example.com"]
   }
   ```
2. Set up alerts in dashboard for high-magnitude events
3. Enable audit logging for Unity Catalog

## Troubleshooting

### Issue: HTTP Connection Fails
**Solution**: Verify USGS API is accessible:
```python
import requests
response = requests.get('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson')
print(response.status_code)  # Should be 200
```

### Issue: Volume Permission Denied
**Solution**: Grant write access:
```sql
GRANT WRITE VOLUME ON VOLUME youtube_dev.bronze.earthquake_data TO `your-user@example.com`;
```

### Issue: Pipeline Schema Mismatch
**Solution**: Drop and recreate silver table:
```sql
DROP TABLE IF EXISTS youtube_dev.silver.earthquake_data;
-- Then re-run pipeline
```

### Issue: Dashboard Shows No Data
**Solution**: Check dataset query runs successfully:
```sql
-- Test query directly in SQL editor
SELECT * FROM youtube_dev.silver.earthquake_data LIMIT 10;
```

## Production Best Practices
1. **Security**: Use service principals for job execution
2. **Monitoring**: Set up alerting for job failures
3. **Cost**: Use serverless compute to optimize costs
4. **Data Quality**: Add expectations in DLT pipeline for validation
5. **Backup**: Enable Delta time travel for recovery
6. **Documentation**: Keep README updated with changes
7. **Testing**: Test in dev environment before deploying to prod

## Next Steps
- [ ] Schedule regular data quality checks
- [ ] Add more advanced analytics (anomaly detection, predictions)
- [ ] Implement incremental processing for efficiency
- [ ] Create separate dev/staging/prod environments
- [ ] Set up CI/CD with GitHub Actions
- [ ] Add unit tests for transformation logic
