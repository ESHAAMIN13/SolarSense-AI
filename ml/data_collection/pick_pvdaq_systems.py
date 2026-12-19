import pandas as pd

df = pd.read_csv("ml/datasets/raw/pvdaq_systems.csv")
df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

print("Climate types in the list (Koppen code: count):")
print(df["kg_climate"].value_counts().head(12).to_string())
print()

good = df[
    (df["qa_status"] == "pass")
    & (df["tracking"] == "fixed")
    & (df["years"] >= 2)
    & (df["kg_climate"].astype(str).str.startswith("B"))
    & (df["dc_capacity_kW"].between(1, 30))
].copy()

cols = ["system_id", "system_public_name", "site_location", "kg_climate",
        "dc_capacity_kW", "type", "azimuth", "tilt", "years",
        "available_sensor_channels"]
print(f"Candidate systems (arid climate, QA pass, fixed, >=2 years, 1-30 kW): {len(good)}")
print(good.sort_values("years", ascending=False)[cols].head(15).to_string(index=False))
