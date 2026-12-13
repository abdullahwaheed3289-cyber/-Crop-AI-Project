# Integrated dataset

| File | Purpose |
|---|---|
| `crop_recommendation.csv` | Cleaned dataset used by the application: 1,000 records, 10 balanced crop classes, 0 missing values, 0 duplicates. |
| `X_test.csv` | The 200 held-out input rows matching the deterministic 80/20 stratified evaluation split (`random_state=42`). |

## Schema

| Column | Type | Notes |
|---|---|---|
| `N` | numeric | Nitrogen, kg/ha |
| `P` | numeric | Phosphorus, kg/ha |
| `K` | numeric | Potassium, kg/ha |
| `temperature` | numeric | °C |
| `humidity` | numeric | % |
| `ph` | numeric | 0–14 |
| `rainfall` | numeric | mm |
| `label` | text | Crop name (`crop` / `crop_name` aliases are also accepted) |

The loader in `backend/preprocessing.py` is case-insensitive for these aliases and drops
rows that cannot be parsed. To use a file elsewhere, set `CROP_DATA_PATH`.
