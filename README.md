````markdown
# ELK SOC – Cyber Attack Monitoring Platform

## Overview

This project implements a complete SOC (Security Operations Center) monitoring platform using the ELK Stack:

- Elasticsearch
- Logstash
- Kibana

The objective is to simulate a real-world cybersecurity monitoring pipeline capable of:

- ingesting cyber attack events,
- processing and transforming logs,
- indexing data,
- visualizing attacks through Kibana dashboards.

The architecture also integrates MongoDB as a source database and Python scripts for data preparation.

---

# Architecture

```text
Dataset CSV
     ↓
Python preprocessing
     ↓
MongoDB
     ↓
Logstash
     ↓
Elasticsearch
     ↓
Kibana Dashboard
````

---

# Technologies Used

| Technology           | Role                          |
| -------------------- | ----------------------------- |
| Docker               | Containerization              |
| Docker Compose       | Multi-container orchestration |
| Elasticsearch 7.16.2 | Indexing and searching        |
| Kibana 7.16.2        | Visualization and dashboards  |
| Logstash 7.16.2      | ETL pipeline                  |
| MongoDB 6            | Source database               |
| Mongo Express        | MongoDB web UI                |
| Python               | Data preprocessing            |

---

# Project Structure

```text
elk-soc/
│
├── docker-compose.yml
├── Dockerfile.logstash
│
├── data/
│   ├── raw.csv
│   └── attacks.jsonl
│
├── prepare_data.py
├── insert_mongo.py
│
└── logstash/
    └── pipeline/
        └── logstash.conf
```

---

# Services

## Elasticsearch

Stores and indexes security events.

### Access

* URL: [http://localhost:9200](http://localhost:9200)

---

## Kibana

Visualization platform for dashboards and analytics.

### Access

* URL: [http://localhost:5601](http://localhost:5601)

---

## MongoDB

Stores transformed attack events before ingestion by Logstash.

### Access

* Port: 27017

---

## Mongo Express

MongoDB administration interface.

### Access

* URL: [http://localhost:8081](http://localhost:8081)

---

## Logstash

Processes events from MongoDB and sends them to Elasticsearch.

---

# Docker Compose

Main services are defined in `docker-compose.yml`.

## Start the stack

```bash
docker compose up -d --build
```

## Stop the stack

```bash
docker compose down
```

## Check running containers

```bash
docker compose ps
```

## View Logstash logs

```bash
docker logs -f logstash
```

---

# Custom Logstash Image

The official Logstash image does not include the MongoDB input plugin.

A custom Docker image was created.

## Dockerfile.logstash

```dockerfile
FROM docker.elastic.co/logstash/logstash:7.16.2

RUN bin/logstash-plugin install logstash-input-mongodb
```

---

# Data Processing Pipeline

## Step 1 – Raw Dataset

The project uses a CSV dataset containing:

* network protocols,
* login attempts,
* attack detections,
* session duration,
* packet size,
* browser information,
* encryption usage.

---

## Step 2 – Data Preparation

The script `prepare_data.py`:

* cleans data,
* generates timestamps,
* renames fields,
* creates SOC fields,
* exports JSONL.

### Example transformations

```python
df["attack_type"] = df["attack_detected"].apply(
    lambda x: "malicious" if int(x) == 1 else "normal"
)

df["severity"] = (df["ip_reputation_score"] * 10).round().astype(int)
```

---

# Example Generated Event

```json
{
  "event_id": "SID_00001",
  "protocol": "TCP",
  "attack_type": "malicious",
  "severity": 6,
  "login_attempts": 4,
  "failed_logins": 1,
  "network_packet_size": 599,
  "session_duration": 492.98,
  "encryption_used": "DES",
  "browser_type": "Edge",
  "unusual_time_access": 0,
  "attack_detected": 1,
  "sensor": "kaggle-network-dataset"
}
```

---

# MongoDB Insertion

The processed JSONL data is inserted into MongoDB.

## Database

```text
soc
```

## Collection

```text
attacks
```

---

# Logstash Pipeline

## logstash.conf

```ruby
input {
  mongodb {
    uri => "mongodb://mongodb:27017/soc"
    collection => "attacks"
    placeholder_db_dir => "/tmp"
    placeholder_db_name => "logstash_mongo_state.db"
    batch_size => 1000
  }
}

filter {
  date {
    match  => ["event_time", "ISO8601"]
    target => "@timestamp"
  }

  mutate {
    convert => {
      "severity" => "integer"
      "login_attempts" => "integer"
      "failed_logins" => "integer"
      "network_packet_size" => "integer"
      "session_duration" => "float"
      "unusual_time_access" => "integer"
      "attack_detected" => "integer"
    }

    remove_field => ["_id", "event_time"]
  }
}

output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "soc-attacks-%{+YYYY.MM}"
  }

  stdout { codec => dots }
}
```

---

# Elasticsearch Verification

## List indices

```bash
curl http://localhost:9200/_cat/indices?v
```

## Count indexed documents

```bash
curl http://localhost:9200/soc-attacks-*/_count
```

---

# Kibana Configuration

## Create Index Pattern

Index pattern:

```text
soc-attacks-*
```

Time field:

```text
@timestamp
```

---

# Dashboards and Visualizations

The project includes several Kibana visualizations.

---

## 1. Attacks Over Time

Displays attack activity evolution over time.

### Goal

* detect spikes,
* identify anomalies,
* monitor attack waves.

---

## 2. Malicious vs Normal

Pie chart showing:

* malicious events,
* normal traffic.

---

## 3. Severity Distribution

Histogram showing attack severity levels.

---

# Final Dashboard

Dashboard name:

```text
SOC – Cyber Attacks Monitoring
```

Contains:

* attack timeline,
* malicious vs normal distribution,
* severity distribution.

---

# Problems Encountered

## 1. Docker Volume Permission Issue

### Error

```text
Permission denied
Operation not permitted
```

### Solution

Moved MongoDB placeholder storage to `/tmp`.

```ruby
placeholder_db_dir => "/tmp"
```

---

## 2. Timestamp Error

### Error

```text
wrong argument type String (expected LogStash::Timestamp)
```

### Cause

Timestamp stored as String.

### Solution

Generated proper ISO8601 timestamps in Python preprocessing.

---

# Skills Demonstrated

## DevOps

* Docker
* Docker Compose
* Container networking
* Volume management

## ELK Stack

* Elasticsearch
* Kibana
* Logstash pipelines

## Data Engineering

* ETL pipelines
* Data transformation
* Log normalization

## Cybersecurity

* SOC monitoring
* Attack analysis
* SIEM concepts

---

# Future Improvements

Possible enhancements:

* Add real-time alerting,
* Integrate Wazuh,
* Add anomaly detection,
* Deploy on Kubernetes,
* Add authentication/security,
* Integrate threat intelligence feeds.

---

# Conclusion

This project successfully implements a complete SOC monitoring pipeline using ELK Stack.

The platform demonstrates:

* centralized logging,
* event processing,
* attack indexing,
* real-time visualization,
* cybersecurity analytics.

It also provides hands-on experience with modern DevOps and Security Operations tools used in professional environments.

```
```
