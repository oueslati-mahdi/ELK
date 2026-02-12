import json
from pymongo import MongoClient, ASCENDING

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "soc"
COL_NAME = "attacks"
JSONL_PATH = "data/attacks.jsonl"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
col = db[COL_NAME]

# (Optionnel mais recommandé) éviter doublons si tu relances
# Ici on utilise event_id comme clé unique
col.create_index([("event_id", ASCENDING)], unique=True)

docs = []
with open(JSONL_PATH, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        docs.append(json.loads(line))

if not docs:
    print("❌ Aucun document trouvé dans data/attacks.jsonl")
    raise SystemExit(1)

inserted = 0
skipped = 0
BATCH = 1000

for i in range(0, len(docs), BATCH):
    chunk = docs[i:i+BATCH]
    try:
        res = col.insert_many(chunk, ordered=False)
        inserted += len(res.inserted_ids)
    except Exception as e:
        # En cas de doublons (unique index), Mongo va rejeter certains docs
        # On compte juste approximativement
        # (c’est acceptable pour un mini-projet)
        msg = str(e)
        if "duplicate key error" in msg:
            # On ne peut pas facilement compter exactement sans parsing,
            # mais on sait que le batch n'a pas tout été inséré.
            skipped += 1
        else:
            raise

print(f"✅ MongoDB load done. Inserted ~= {inserted} docs. (some duplicates may be skipped)")
print(f"Collection: {DB_NAME}.{COL_NAME}")
