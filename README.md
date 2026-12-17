# Powering AI: Energy and Water Demand of Frontier AI Data Centers

Data Literacy project, WiSe 2026/27, University of Tübingen

**Group:** 13
**GitHub:** https://github.com/naromeroe/powering-ai-datacenters

**Team members:**

- Mansi Pachori
- Norbert Romero
- Ricada Kia Rutsche
- Erik Lahuerta Artieda

## Motivation

Training and running large AI models needs very big data centers, and they use a lot of electricity and water. This is becoming a problem for power grids and for the communities around them. Most numbers in the news come from company announcements. Epoch AI collected data about the power capacity of single AI data centers over time, so we can measure the growth with real data and check if the plans of the companies fit with the growth we see until now.

## Research questions

**Main question:** How fast is the power demand of AI data centers growing, and what drives it (owner, country, compute capacity)?

**Secondary question:** How much water do AI data centers use per MW of power, and how does it vary between sites?

**Hypotheses:**

- **H1:** The total power capacity of the data centers grows approximately exponentially.
- **H2:** The capacity planned for 2027–2030 is different from what we get if we continue the trend we observe until now.
- **H3:** Compute capacity (H100 equivalents) explains most of the differences in power between data centers.

## Dataset

**Source:** Epoch AI, *AI Data Centers*, https://epoch.ai/data/ai-data-centers (license CC BY 4.0, downloaded December 2026). The original files are in `data/raw/`.

Epoch AI builds this dataset from satellite images, permits and public documents, and gives sources for every observation. We chose it because it is the most detailed public dataset about AI data centers and it has dates, so we can study growth over time.

| File | Rows | Content |
|---|---|---|
| `data_centers.csv` | 101 | One row per data center: owner, country, power, H100 equivalents, cost |
| `data_center_timelines.csv` | 619 | Observations with dates (2018–2030): power (MW), IT power, H100 equivalents, costs, water use |
| `data_center_chip_quantities.csv` | 272 | Chips per data center and date |
| `chip_types.csv` | 33 | Chip specifications |
| `data_center_cooling_towers.csv`, `data_center_chillers.csv` | 527 / 143 | Cooling equipment used by Epoch for the estimations |

Some first observations:

- 79 of the 101 data centers are in the US. The biggest owners are Google (20), Meta (18), CoreWeave (9) and Microsoft (7).
- Every data center has between 3 and 14 observations, at irregular dates.
- 102 observations have dates in the future, so they are **plans**, not real data.
- Water use is only available for 26 data centers.

**Preprocessing** (`src/build_dataset.py`):

1. Merge the timeline with owner and country
2. Remove the confidence tags from the owner names (e.g. "Google #confident" → "Google")
3. Mark every row as `observed` or `planned`
4. Build a monthly series of total power: for each month we take the last known value of each data center and sum them

## Methods (plan)

1. **Exploratory analysis:** power over time (log scale), differences by owner and country, missing data
2. **Growth rate:** log-linear regression of total power on time, ln(MW) = a + b·t, to get the yearly growth rate and the doubling time (ln 2 / b), with bootstrap confidence intervals
3. **Projection:** fit the model only on observed data and compare the projection for 2027–2030 with the planned capacity. As a check, we fit the model until 2025 and test how well it predicts 2026
4. **Drivers:** regression of power on H100 equivalents, and growth by owner and country
5. **Water:** water use per MW for the 26 data centers with data (descriptive)

**Alternatives:** We discussed time series models like ARIMA or exponential smoothing. They need a regular and long series, but our data per data center is short, the dates are irregular and some values are only plans. That is why we start with a simple growth model on the monthly total. If the total series is good enough, we will compare it with exponential smoothing. We also want to test a logistic (saturating) model instead of exponential growth.

## Limitations

- The dataset only covers large frontier AI data centers, mostly in the US, not all data centers in the world. Part of the growth can come from new data centers entering the dataset.
- The values are estimations by Epoch, not measured consumption.
- We have capacity (MW), not the real energy used (MWh).
- Planned values can change or be cancelled. After 2028 the planned series is flat because only announced projects are included.
- Water data only for 26 data centers, so results about water are uncertain.

## Timeline

| When | What |
|---|---|
| 18 Dec 2026 | Topic and repository |
| January 2027 | Cleaning, exploratory analysis, first figures |
| January – February 2027 | Models, projections, water analysis |
| 8 Feb 2027 | Report |
| 15–17 Feb 2027 | Presentation and defense |

## Repository structure

```
data/raw/          original files from Epoch AI
data/processed/    cleaned data (created by src/build_dataset.py)
src/               scripts
figures/           plots
docs/              analysis log (decisions we take during the project)
```

## How to run

```
pip install -r requirements.txt
python src/build_dataset.py
python src/first_figures.py
```

## Citation

Epoch AI, ‘AI data centers’. Published online at epoch.ai. Retrieved from https://epoch.ai/data/ai-data-centers. CC BY 4.0.
