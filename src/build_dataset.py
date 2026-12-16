# Build the cleaned datasets from the raw Epoch AI files
#
# Creates two files in data/processed/:
#   site_timeline_clean.csv -> one row per data center and date, with owner and country,
#                              and a column that says if the row is observed or planned
#   monthly_aggregate.csv   -> total power (MW) of all data centers per month
#
# Run from the main folder: python src/build_dataset.py

from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")

# rows with a date after this are plans of the companies, not real observations
CUTOFF = pd.Timestamp("2026-12-01")


def remove_tags(text):
    # Epoch adds tags like "Google #confident" -> we only keep "Google"
    if pd.isna(text):
        return text
    parts = [p.split("#")[0].strip() for p in str(text).split(",")]
    return ", ".join(p for p in parts if p)


# --- data center info (one row per site) ---
sites = pd.read_csv(RAW / "data_centers.csv")
sites = sites[["Name", "Owner", "Country", "Current power (MW)", "Current H100 equivalents"]]
sites = sites.rename(columns={"Name": "data_center", "Owner": "owner", "Country": "country"})
sites["owner"] = sites["owner"].apply(remove_tags)

# --- timeline (several dated rows per site) ---
tl = pd.read_csv(RAW / "data_center_timelines.csv", parse_dates=["Date"])
tl = tl.rename(columns={
    "Data center": "data_center",
    "Date": "date",
    "Power (MW)": "power_mw",
    "IT power (MW)": "it_power_mw",
    "H100 equivalents": "h100e",
    "Water use (MGD)": "water_mgd",
    "Total capital cost (2025 USD billions)": "capex_busd",
})
tl = tl[["data_center", "date", "power_mw", "it_power_mw", "h100e", "water_mgd", "capex_busd"]]
tl = tl.sort_values(["data_center", "date"])
tl["status"] = "observed"
tl.loc[tl["date"] > CUTOFF, "status"] = "planned"

# merge both tables
merged = tl.merge(sites, on="data_center", how="left")

# --- monthly total power ---
# the dates are irregular, so for every month we take the last known value
# of each data center and carry it forward until the next observation
tl["month"] = tl["date"].dt.to_period("M").dt.to_timestamp()
months = pd.date_range(tl["month"].min(), tl["month"].max(), freq="MS")
per_site = (tl.groupby(["data_center", "month"])["power_mw"].last()
              .unstack("data_center")
              .reindex(months)
              .ffill()
              .fillna(0))

monthly = pd.DataFrame({
    "month": months,
    "total_power_mw": per_site.sum(axis=1).values,
    "n_sites_operating": (per_site > 0).sum(axis=1).values,
})
monthly["status"] = "observed"
monthly.loc[monthly["month"] > CUTOFF, "status"] = "planned"

# save
OUT.mkdir(parents=True, exist_ok=True)
merged.to_csv(OUT / "site_timeline_clean.csv", index=False)
monthly.to_csv(OUT / "monthly_aggregate.csv", index=False)

print("data centers:", merged["data_center"].nunique())
print("observations:", len(merged), "| planned:", (merged["status"] == "planned").sum())
print("data centers with water data:", merged.loc[merged["water_mgd"].notna(), "data_center"].nunique())
