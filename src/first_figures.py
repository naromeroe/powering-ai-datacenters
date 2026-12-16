# First figure: total power of the tracked AI data centers over time
# Run after build_dataset.py: python src/first_figures.py

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

monthly = pd.read_csv("data/processed/monthly_aggregate.csv", parse_dates=["month"])

plt.figure(figsize=(7, 4))
observed = monthly[monthly["status"] == "observed"]
planned = monthly[monthly["status"] == "planned"]
plt.plot(observed["month"], observed["total_power_mw"] / 1000, label="observed")
plt.plot(planned["month"], planned["total_power_mw"] / 1000, "--", label="planned")

plt.yscale("log")
plt.xlabel("Year")
plt.ylabel("Total power (GW, log scale)")
plt.title("Power of tracked AI data centers")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

Path("figures").mkdir(exist_ok=True)
plt.savefig("figures/total_power_over_time.png", dpi=150)
print("saved figures/total_power_over_time.png")
