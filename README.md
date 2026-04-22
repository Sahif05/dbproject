# Shipping Database Project

A MySQL database modelling container-ship voyages between Helsinki and Tallinn. Real voyage data is sourced from Kaggle; customer, shipment, container, and inspection data is synthetically generated.

---

## Prerequisites

| Tool | Version | Download |
|---|---|---|
| Python | 3.14+ | https://www.python.org/downloads/ |
| uv | latest | https://docs.astral.sh/uv/getting-started/installation/ |
| MySQL Community Server | 8.x | https://dev.mysql.com/downloads/mysql/ |
| MySQL Workbench | 8.x | https://dev.mysql.com/downloads/workbench/ |

---

## 1. Clone and install dependencies

```bash
git clone https://github.com/Sahif05/dbproject.git
cd dbproject
uv sync
```

`uv sync` reads `pyproject.toml` and `uv.lock` and installs all dependencies into a local `.venv`.

---

## 2. Set up Kaggle API credentials

The raw data comes from the Kaggle dataset [`bobaaayoung/container-ship-data-collection`](https://www.kaggle.com/datasets/bobaaayoung/container-ship-data-collection).

**Get your API key:**
1. Log in to [kaggle.com](https://www.kaggle.com)
2. Go to your profile → **Settings** → **API** → **Create New Token**
3. This downloads a `kaggle.json` file containing your username and key

**Add credentials to the project:**

Create a `.env` file in the project root:

```
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_api_key
```

Replace the values with the `username` and `key` fields from your downloaded `kaggle.json`.

---

## 3. Run the data pipeline

Run each script in order:

```bash
# Step 1 — Download and inspect the raw dataset
uv run kaggle.py

# Step 2 — Clean the raw data → data/clean/
uv run clean.py

# Step 3 — Generate synthetic data → data/synthetic/
uv run synth.py

# Step 4 — Generate SQL inserts → sql/load_all_data.sql
uv run gen.py
```

After these steps your `data/` folder will contain:

```
data/
  clean/
    ports.csv
    vessels.csv
    voyages.csv
  synthetic/
    customers.csv
    orders.csv
    shipments.csv
    containers.csv
    inspections.csv
```

---

## 4. Set up the database in MySQL Workbench

### Connect to your MySQL server

1. Open MySQL Workbench
2. Click **+** next to **MySQL Connections**
3. Set **Connection Name** to anything (e.g. `local`)
4. Leave **Hostname** as `127.0.0.1` and **Port** as `3306`
5. Set **Username** to `root` (or your MySQL user)
6. Click **Test Connection**, enter your password, then **OK**

### Create the schema

1. Open the connection you just created
2. Go to **File → Open SQL Script** and open `sql/schema.sql`
3. Click the lightning bolt **Execute** button (or press `Ctrl+Shift+Enter`)
4. This creates the `shipping_db` database and all 8 tables

### Create the views

1. **File → Open SQL Script** → open `sql/view.sql`
2. Execute — this creates `vw_container_tracking` and `vw_delayed_voyages`

### Load all data

1. **File → Open SQL Script** → open `sql/load_all_data.sql`
2. Execute — this truncates all tables and inserts all rows
3. A verification query at the end shows row counts per table

---

## 5. Run the SQL operations

All operation files are in `sql/operations/`. Open any of them in Workbench and execute:

| File | What it does |
|---|---|
| `insert.sql` | Example inserts for a new customer, order, and inspection |
| `update.sql` | Update order status, container location, and bulk shipment delivery |
| `delete.sql` | Delete the latest inspection; delete cancelled orders and their shipments |
| `search.sql` | Search voyages by vessel, containers by port, orders by country and price |
| `reports.sql` | Fleet voyage stats, on-time performance, and container type breakdown |

To run a specific file:
1. **File → Open SQL Script** → select the file
2. Make sure the `shipping_db` database is selected in the schema dropdown (top-left)
3. Execute

---

## Project structure

```
dbproject/
  sql/
    schema.sql           # Table definitions
    view.sql             # Views
    load_all_data.sql    # Generated INSERT statements (all tables)
    operations/
      insert.sql
      update.sql
      delete.sql
      search.sql
      reports.sql
  data/
    clean/               # Cleaned real voyage data (CSV)
    synthetic/           # Faker-generated customer/shipment data (CSV)
  kaggle.py              # Download + inspect raw dataset
  clean.py               # Clean raw data → data/clean/
  synth.py               # Generate synthetic data → data/synthetic/
  gen.py                 # Generate sql/load_all_data.sql from CSVs
  pyproject.toml
  uv.lock
```

---

## Database schema overview

```
Port ──────────────────────────────────────────────┐
Vessel ──┐                                          │
         └── Voyage ──┐                             │
                      └── Shipment ──┐              │
Customer ── CustomerOrder ───────────┘              │
                      └── Container ── Inspection   │
                                   └───────────────┘
```

- **Port** — Helsinki (FIHEL) and Tallinn (EETLL)
- **Vessel** — 4 real ferry vessels (Europa, Finlandia, Star, Megastar)
- **Voyage** — real scheduled/actual departure and arrival times
- **Customer / CustomerOrder** — synthetic freight customers and orders
- **Shipment** — links an order to a voyage
- **Container** — individual containers per shipment
- **Inspection** — port inspections per container
