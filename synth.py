"""
synthesize.py

Generates synthetic data for the 5 remaining tables:
  - Customer
  - CustomerOrder
  - Shipment
  - Container
  - Inspection

Output CSVs to data/synthetic/, which you'll then load into MySQL.

Run with: uv run synthesize.py
"""

import os
import random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()
random.seed(42)  # For reproducibility

SYNTHETIC_DIR = "data/synthetic"
os.makedirs(SYNTHETIC_DIR, exist_ok=True)

# Real data from the database
REAL_PORTS = [
    {"port_id": 1, "unlocode": "EETLL"},
    {"port_id": 2, "unlocode": "FIHEL"},
]

REAL_VOYAGES = pd.read_csv("data/clean/voyages.csv")


# ============================================================
# 1. CUSTOMER (~20 companies)
# ============================================================
print("Generating Customer...")

customers = []
for i in range(1, 21):
    customers.append({
        "customer_id": i,
        "company_name": fake.company(),
        "contact_name": fake.name(),
        "contact_email": fake.email(),
        "contact_phone": fake.phone_number()[:30],  # Cap at 30 chars
        "country": random.choice(["Finland", "Estonia", "Sweden", "Germany", "Poland"]),
    })

customers_df = pd.DataFrame(customers)
customers_df.to_csv(os.path.join(SYNTHETIC_DIR, "customers.csv"), index=False)
print(f"  Wrote {len(customers_df)} customers")


# ============================================================
# 2. CUSTOMER ORDER (~40 orders)
# ============================================================
print("Generating CustomerOrder...")

orders = []
order_id = 1

for _ in range(40):
    customer = random.choice(customers)
    
    # Order date somewhere in 2018 (overlaps with voyage data)
    order_date = fake.date_time_between(start_date=datetime(2018, 1, 1), end_date=datetime(2018, 12, 31))
    
    # Pick two different ports for origin/destination
    origin = random.choice(REAL_PORTS)
    destination = random.choice([p for p in REAL_PORTS if p["port_id"] != origin["port_id"]])
    
    orders.append({
        "order_id": order_id,
        "customer_id": customer["customer_id"],
        "order_date": order_date,
        "origin_port_id": origin["port_id"],
        "dest_port_id": destination["port_id"],
        "total_price": round(random.uniform(5000, 50000), 2),
        "order_status": random.choice(["pending", "confirmed", "in_transit", "delivered", "cancelled"]),
    })
    order_id += 1

orders_df = pd.DataFrame(orders)
orders_df.to_csv(os.path.join(SYNTHETIC_DIR, "orders.csv"), index=False)
print(f"  Wrote {len(orders_df)} orders")


# ============================================================
# 3. SHIPMENT (~50 shipments)
# ============================================================
print("Generating Shipment...")

shipments = []
shipment_id = 1

for _ in range(50):
    order = random.choice(orders)
    voyage = random.choice(REAL_VOYAGES.to_dict("records"))
    
    shipments.append({
        "shipment_id": shipment_id,
        "order_id": order["order_id"],
        "voyage_id": voyage["voyage_id"],
        "shipment_status": random.choice(["booked", "loaded", "departed", "arrived", "delivered"]),
        "bill_of_lading": f"BOL{shipment_id:06d}",  # e.g. BOL000001
    })
    shipment_id += 1

shipments_df = pd.DataFrame(shipments)
shipments_df.to_csv(os.path.join(SYNTHETIC_DIR, "shipments.csv"), index=False)
print(f"  Wrote {len(shipments_df)} shipments")


# ============================================================
# 4. CONTAINER (~150 containers)
# ============================================================
print("Generating Container...")

containers = []
container_id = 1

# Container types
container_types = ["20GP", "40GP", "40HC", "20RF", "40RF"]

# Owner codes (first 3 chars of container number)
owner_codes = ["MSC", "MAEU", "COSCO", "CMA", "EVERGREEN", "HAPAG"]

for _ in range(150):
    shipment = random.choice(shipments)
    container_type = random.choice(container_types)
    owner_code = random.choice(owner_codes)
    
    # Container number: OWNERID + serial + check digit
    # Format: OWNER1234567 (11 chars total)
    owner_part = owner_code[:3]
    serial = str(random.randint(100000, 999999))
    check = str(random.randint(0, 9))
    container_number = (owner_part + serial + check)[:11].ljust(11, "0")
    
    # Current port: either null (on a vessel) or one of the 2 ports
    current_port = random.choice([None, None, 1, 2])  # 2/3 chance of NULL (on vessel)
    
    containers.append({
        "container_id": container_id,
        "container_number": container_number,
        "container_type": container_type,
        "shipment_id": shipment["shipment_id"],
        "current_port_id": current_port,
        "weight_kg": round(random.uniform(500, 25000), 2),
    })
    container_id += 1

containers_df = pd.DataFrame(containers)
containers_df.to_csv(os.path.join(SYNTHETIC_DIR, "containers.csv"), index=False)
print(f"  Wrote {len(containers_df)} containers")


# ============================================================
# 5. INSPECTION (~30 inspections)
# ============================================================
print("Generating Inspection...")

inspections = []
inspection_id = 1

for _ in range(30):
    container = random.choice(containers)
    port = random.choice(REAL_PORTS)
    
    # Inspection date sometime in 2018
    inspection_date = fake.date_time_between(start_date=datetime(2018, 1, 1), end_date=datetime(2018, 12, 31))
    
    inspections.append({
        "inspection_id": inspection_id,
        "container_id": container["container_id"],
        "port_id": port["port_id"],
        "inspection_date": inspection_date,
        "inspector_name": fake.name(),
        "result": random.choice(["pass", "fail", "hold"]),
        "notes": random.choice([
            "Routine inspection, no issues",
            "Minor damage noted, approved for transit",
            "Container held for further inspection",
            "Contents verified, sealed",
            None,
        ]),
    })
    inspection_id += 1

inspections_df = pd.DataFrame(inspections)
inspections_df.to_csv(os.path.join(SYNTHETIC_DIR, "inspections.csv"), index=False)
print(f"  Wrote {len(inspections_df)} inspections")


# ============================================================
# Summary
# ============================================================
print("\n" + "=" * 60)
print("SYNTHETIC DATA GENERATION COMPLETE")
print("=" * 60)
print(f"Customer:       {len(customers_df):3d} rows -> {SYNTHETIC_DIR}/customers.csv")
print(f"CustomerOrder:  {len(orders_df):3d} rows -> {SYNTHETIC_DIR}/orders.csv")
print(f"Shipment:       {len(shipments_df):3d} rows -> {SYNTHETIC_DIR}/shipments.csv")
print(f"Container:      {len(containers_df):3d} rows -> {SYNTHETIC_DIR}/containers.csv")
print(f"Inspection:     {len(inspections_df):3d} rows -> {SYNTHETIC_DIR}/inspections.csv")
print("=" * 60)
print("\nNext: Run generate_inserts.py (updated version) to convert")
print("these to INSERT statements, or use Workbench's import wizard.")