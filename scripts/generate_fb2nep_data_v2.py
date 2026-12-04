import pandas as pd
import numpy as np
from pathlib import Path

# Set seed
np.random.seed(11088)

# Sample size
n = 25000

# Define centres from the Shire with different proportions
centres = np.random.choice(
    ["Hobbiton", "Frogmorton", "Tuckborough"],
    size=n,
    p=[0.4, 0.35, 0.25]
)

# Define base data frame
df = pd.DataFrame({
    "id": range(1, n + 1),
    "centre": centres,
})

# Centre-specific shifts
centre_shift = {
    "Hobbiton": {"BMI": -1, "smoking": [0.6, 0.25, 0.15]},
    "Frogmorton": {"BMI": 1, "smoking": [0.4, 0.3, 0.3]},
    "Tuckborough": {"BMI": 0, "smoking": [0.5, 0.3, 0.2]}
}

# Fill remaining data
df["age"] = np.random.normal(55, 10, n).round().astype(int)
df["sex"] = np.random.choice(["female", "male"], n)
df["social_class"] = np.random.choice(["ABC1", "C2DE"], n, p=[0.6, 0.4])

# Define base structure for smoking probs based on centre, sex, and social_class
def get_smoking_probs(centre, sex, social_class):
    base = np.array(centre_shift[centre]["smoking"])
    sex_adj = np.array([0.95, 1.00, 1.05]) if sex == "male" else np.array([1.05, 1.00, 0.95])
    class_adj = np.array([1.10, 1.00, 0.90]) if social_class == "C2DE" else np.array([0.90, 1.00, 1.10])
    probs = base * sex_adj * class_adj
    probs /= probs.sum()
    return probs

# Generate smoking status considering all three variables
df["smoking_status"] = [
    np.random.choice(["never", "former", "current"],
                     p=get_smoking_probs(c, s, sc))
    for c, s, sc in zip(df["centre"], df["sex"], df["social_class"])
]

# BMI now depends on age, social class, and centre
age_effect = 0.05 * (df["age"] - 55)
class_effect = df["social_class"].map({"ABC1": -0.5, "C2DE": 0.5})
centre_effect = df["centre"].map({k: v["BMI"] for k, v in centre_shift.items()})
noise = np.random.normal(0, 2, n)
df["BMI"] = 27 + age_effect + class_effect + centre_effect + noise

# Physical activity
df["physical_activity"] = np.random.choice(["active", "inactive"], n, p=[0.6, 0.4])

# Nutrient intake
df["fat"] = np.random.normal(75, 20, n).clip(20, 150)
df["carbs"] = np.random.normal(250, 50, n).clip(100, 400)
df["protein"] = np.random.normal(80, 15, n).clip(30, 150)
df["energy"] = df["fat"] * 9 + df["carbs"] * 4 + df["protein"] * 4 + np.random.normal(0, 100, n)
df["fibre"] = np.random.normal(18, 5, n).clip(5, 35)
df["sfa"] = df["fat"] * np.random.normal(0.35, 0.05, n)

# Genetic risk factors
df["Boromir_gene"] = np.random.choice([0, 1], size=n, p=[0.9, 0.1])
df["Gollum_gene"] = np.random.choice([0, 1], size=n, p=[0.8, 0.2])

# Risk from each factor (simplified logistic model)
log_odds = (
    0.03 * df["age"] +
    0.05 * (df["sex"] == "male").astype(int) +
    0.04 * df["BMI"] +
    0.3 * (df["smoking_status"] == "current").astype(int) +
    0.2 * (df["physical_activity"] == "inactive").astype(int) +
    0.02 * df["fat"] +
    0.3 * df["Boromir_gene"] +
    0.02 * df["fat"] * df["Gollum_gene"] -
    10
)

# Disease status
prob = 1 / (1 + np.exp(-log_odds))
df["disease"] = np.random.binomial(1, prob)

# SBP as continuous outcome (influenced by many of the same factors)
df["SBP"] = (
    120 +
    0.5 * (df["age"] - 55) +
    0.8 * df["BMI"] +
    4 * (df["smoking_status"] == "current").astype(int) +
    2 * (df["Boromir_gene"] == 1).astype(int) +
    np.random.normal(0, 10, n)
)

# Mortality risk, simplified
mortality_log_odds = (
    0.04 * df["age"] +
    0.05 * df["disease"] +
    0.05 * df["Boromir_gene"] +
    0.1 * (df["SBP"] > 140).astype(int) -
    8
)
mortality_prob = 1 / (1 + np.exp(-mortality_log_odds))
df["mortality"] = np.random.binomial(1, mortality_prob)

# Round relevant values
df["SBP"] = df["SBP"].round(1)
df["BMI"] = df["BMI"].round(1)
df["fat"] = df["fat"].round(1)
df["carbs"] = df["carbs"].round(1)
df["protein"] = df["protein"].round(1)
df["energy"] = df["energy"].round(0)
df["fibre"] = df["fibre"].round(1)
df["sfa"] = df["sfa"].round(1)

# Save to CSV



# Save to scripts directory
#output_path = Path("scripts")
#output_path.mkdir(exist_ok=True)
#df.to_csv(output_path / "fb2nep_data.csv", index=False)
