import pandas as pd
import json
from datetime import datetime, timedelta, timezone
import random

INPUT_CSV = "data/raw.csv"
OUTPUT_JSONL = "data/attacks.jsonl"

df = pd.read_csv(INPUT_CSV)

# Générer un event_time réaliste (sur les 14 derniers jours) - en string ISO8601
now = datetime.now(timezone.utc)
df["event_time"] = [
    (now - timedelta(minutes=random.randint(0, 60 * 24 * 14)))
    .isoformat()
    .replace("+00:00", "Z")
    for _ in range(len(df))
]

# Renommage + nettoyage
df = df.rename(columns={
    "session_id": "event_id",
    "protocol_type": "protocol",
})

# Champs dérivés SOC
df["attack_type"] = df["attack_detected"].apply(
    lambda x: "malicious" if int(x) == 1 else "normal"
)

df["severity"] = (df["ip_reputation_score"] * 10).round().astype(int)

df["sensor"] = "kaggle-network-dataset"

# Sélection finale des champs utiles
final_cols = [
    "event_time",
    "event_id",
    "protocol",
    "attack_type",
    "severity",
    "login_attempts",
    "failed_logins",
    "network_packet_size",
    "session_duration",
    "encryption_used",
    "browser_type",
    "unusual_time_access",
    "attack_detected",
    "sensor"
]

df = df[final_cols]

# Export JSONL
with open(OUTPUT_JSONL, "w", encoding="utf-8") as f:
    for record in df.to_dict(orient="records"):
        f.write(json.dumps(record) + "\n")

print(f"✅ Converted {len(df)} rows to {OUTPUT_JSONL}")
