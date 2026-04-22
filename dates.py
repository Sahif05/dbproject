# Quick format check — run this as a one-off
import pandas as pd
df = pd.read_csv("data/datasets/bobaaayoung/container-ship-data-collection/versions/1/tracking_db.csv", 
                 low_memory=False, nrows=20)

for col in ['etdSchedule', 'etd', 'atd', 'etaSchedule', 'eta', 'ata']:
    print(f"\n{col} (first 5 values):")
    print(df[col].head().tolist())