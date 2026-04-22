import os
from dotenv import load_dotenv

load_dotenv()
os.environ["KAGGLEHUB_CACHE"] = os.path.join(os.getcwd(), "data")

import kagglehub
import pandas as pd

path = kagglehub.dataset_download("bobaaayoung/container-ship-data-collection")
csv_files = [f for f in os.listdir(path) if f.endswith(".csv")]
df = pd.read_csv(os.path.join(path, csv_files[0]))

print(f"File: {csv_files[0]}")
print(f"Shape: {df.shape}")
print(f"\n--- First 3 rows ---")
print(df.head(3).to_string())

print(f"\n--- Uniqueness ---")
print(f"Unique IMOs (vessels): {df['imo'].nunique()}")
print(f"Unique ships (names): {df['ship'].nunique()}")
print(f"Unique depPorts: {df['depPort'].nunique()}")
print(f"Unique arrPorts: {df['arrPort'].nunique()}")
print(f"Unique voyages (imo + depPort + arrPort + etdSchedule): "
      f"{df.groupby(['imo', 'depPort', 'arrPort', 'etdSchedule']).ngroups}")

print(f"\n--- Sample port codes ---")
print("depPorts sample:", df['depPort'].dropna().unique()[:10].tolist())
print("arrPorts sample:", df['arrPort'].dropna().unique()[:10].tolist())

print(f"\n--- Nulls in key columns ---")
print(df[['imo', 'ship', 'depPort', 'arrPort', 'etdSchedule', 'etaSchedule']].isnull().sum())

print(f"\n--- Date range ---")
if 'updated' in df.columns:
    print(f"Updated range: {df['updated'].min()} to {df['updated'].max()}")
if 'etdSchedule' in df.columns:
    print(f"ETD range: {df['etdSchedule'].min()} to {df['etdSchedule'].max()}")