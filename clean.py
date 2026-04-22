

import os
import pandas as pd
from collections import Counter

# ---------- Config ----------
RAW_DIR = "data/datasets/bobaaayoung/container-ship-data-collection"
CLEAN_DIR = "data/clean"
os.makedirs(CLEAN_DIR, exist_ok=True)


# ---------- Helpers ----------
def parse_mixed_dates(series):
 
    return pd.to_datetime(series, format='mixed', dayfirst=True, errors='coerce')


def most_common(series):
    """Return the most frequently occurring value in a Series."""
    values = series.dropna().tolist()
    if not values:
        return None
    return Counter(values).most_common(1)[0][0]


# ---------- Step 1: Find and load the source CSV ----------
print("=" * 60)
print("Step 1: Locating raw CSV...")

# Walk the kagglehub cache to find tracking_db.csv
raw_csv_path = None
for root, dirs, files in os.walk("data"):
    for f in files:
        if f == "tracking_db.csv":
            raw_csv_path = os.path.join(root, f)
            break
    if raw_csv_path:
        break

if not raw_csv_path:
    raise FileNotFoundError(
        "Could not find tracking_db.csv under data/. "
        "Run download.py first."
    )

print(f"Found: {raw_csv_path}")

# low_memory=False silences the dtype warning we saw before
df = pd.read_csv(raw_csv_path, low_memory=False)
print(f"Loaded: {len(df):,} rows, {len(df.columns)} columns")


# ---------- Step 2: Drop columns we don't need ----------
print("\n" + "=" * 60)
print("Step 2: Dropping AIS position columns (no-history decision)...")

cols_to_drop = ['lat', 'long', 'sog', 'cog', 'hdg', 'updated', 'id']
df = df.drop(columns=[c for c in cols_to_drop if c in df.columns])
print(f"Kept columns: {df.columns.tolist()}")


# ---------- Step 3: Normalize dates ----------
# ---------- Step 3: Normalize dates ----------
print("\n" + "=" * 60)
print("Step 3: Normalizing date columns...")

# DD/MM/YYYY HH:MM (European)
dmy_cols = ['etdSchedule', 'etd', 'etaSchedule']

# YYYY-MM-DD HH:MM:SS (ISO)
iso_cols = ['atd']

# MM/DD/YYYY HH:MM (American) — quirk of this dataset
mdy_cols = ['eta', 'ata']

for col in dmy_cols:
    if col in df.columns:
        before = df[col].isnull().sum()
        df[col] = pd.to_datetime(df[col], format='%d/%m/%Y %H:%M', errors='coerce')
        after = df[col].isnull().sum()
        print(f"  {col} (DD/MM/YYYY): {after - before} rows failed to parse")

for col in iso_cols:
    if col in df.columns:
        before = df[col].isnull().sum()
        df[col] = pd.to_datetime(df[col], format='%Y-%m-%d %H:%M:%S', errors='coerce')
        after = df[col].isnull().sum()
        print(f"  {col} (YYYY-MM-DD): {after - before} rows failed to parse")

for col in mdy_cols:
    if col in df.columns:
        before = df[col].isnull().sum()
        df[col] = pd.to_datetime(df[col], format='%m/%d/%Y %H:%M', errors='coerce')
        after = df[col].isnull().sum()
        print(f"  {col} (MM/DD/YYYY): {after - before} rows failed to parse")


# ---------- Step 4: Drop rows missing critical fields ----------
print("\n" + "=" * 60)
print("Step 4: Dropping rows with nulls in critical fields...")

before = len(df)
df = df.dropna(subset=['imo', 'depPort', 'arrPort', 'etdSchedule'])
after = len(df)
print(f"  Dropped {before - after} rows. Remaining: {after:,}")


# ---------- Step 5: Build Vessel table ----------
print("\n" + "=" * 60)
print("Step 5: Building vessels.csv...")

# Most common ship name per IMO (fixes the 4 IMOs / 6 names issue)
vessel_names = df.groupby('imo')['ship'].agg(most_common).reset_index()
vessel_names.columns = ['imo', 'vessel_name']

# Assign surrogate integer PK
vessel_names = vessel_names.sort_values('imo').reset_index(drop=True)
vessel_names.insert(0, 'vessel_id', range(1, len(vessel_names) + 1))

vessel_names.to_csv(os.path.join(CLEAN_DIR, 'vessels.csv'), index=False)
print(f"  Wrote {len(vessel_names)} vessels")
print(vessel_names.to_string(index=False))


# ---------- Step 6: Build Port table ----------
print("\n" + "=" * 60)
print("Step 6: Building ports.csv...")

# Collect unique port codes from both departure and arrival columns
all_ports = pd.concat([df['depPort'], df['arrPort']]).dropna().unique()
all_ports = sorted(all_ports)

# Minimal port reference data (manually enriched)
# The dataset only has 2 ports, both real UN/LOCODE
port_lookup = {
    'FIHEL': {'port_name': 'Helsinki', 'country': 'Finland', 'country_code': 'FI'},
    'EETLL': {'port_name': 'Tallinn',  'country': 'Estonia', 'country_code': 'EE'},
}

ports_df = pd.DataFrame([
    {
        'port_id': i + 1,
        'unlocode': code,
        'port_name': port_lookup.get(code, {}).get('port_name', code),
        'country': port_lookup.get(code, {}).get('country', 'Unknown'),
        'country_code': port_lookup.get(code, {}).get('country_code', '??'),
    }
    for i, code in enumerate(all_ports)
])

ports_df.to_csv(os.path.join(CLEAN_DIR, 'ports.csv'), index=False)
print(f"  Wrote {len(ports_df)} ports")
print(ports_df.to_string(index=False))


# ---------- Step 7: Build Voyage table ----------
print("\n" + "=" * 60)
print("Step 7: Building voyages.csv...")

# A "voyage" = one unique journey. Dedupe the AIS pings.
# Identity: same vessel + same route + same scheduled departure.
voyages = (
    df.groupby(['imo', 'depPort', 'arrPort', 'etdSchedule'], as_index=False)
      .agg({
          'etd': 'first',
          'atd': 'first',
          'etaSchedule': 'first',
          'eta': 'first',
          'ata': 'first',
      })
)

# Map IMO -> vessel_id
imo_to_vessel_id = dict(zip(vessel_names['imo'], vessel_names['vessel_id']))
voyages['vessel_id'] = voyages['imo'].map(imo_to_vessel_id)

# Map port code -> port_id
code_to_port_id = dict(zip(ports_df['unlocode'], ports_df['port_id']))
voyages['dep_port_id'] = voyages['depPort'].map(code_to_port_id)
voyages['arr_port_id'] = voyages['arrPort'].map(code_to_port_id)

# Reorder + rename columns for final output
voyages = voyages.sort_values(['vessel_id', 'etdSchedule']).reset_index(drop=True)
voyages.insert(0, 'voyage_id', range(1, len(voyages) + 1))

voyages = voyages[[
    'voyage_id',
    'vessel_id',
    'dep_port_id',
    'arr_port_id',
    'etdSchedule',
    'etd',
    'atd',
    'etaSchedule',
    'eta',
    'ata',
]]

# Rename to snake_case for MySQL sanity
voyages.columns = [
    'voyage_id',
    'vessel_id',
    'dep_port_id',
    'arr_port_id',
    'scheduled_departure',
    'estimated_departure',
    'actual_departure',
    'scheduled_arrival',
    'estimated_arrival',
    'actual_arrival',
]

voyages.to_csv(os.path.join(CLEAN_DIR, 'voyages.csv'), index=False)
print(f"  Wrote {len(voyages)} voyages")
print(f"\n  First 5 voyages:")
print(voyages.head().to_string(index=False))


# ---------- Summary ----------
print("\n" + "=" * 60)
print("DONE. Clean CSVs written to:", CLEAN_DIR)
print("=" * 60)
print(f"  vessels.csv  →  {len(vessel_names):,} rows")
print(f"  ports.csv    →  {len(ports_df):,} rows")
print(f"  voyages.csv  →  {len(voyages):,} rows")