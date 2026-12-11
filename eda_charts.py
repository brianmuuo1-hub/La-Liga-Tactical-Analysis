"""Deep tactical EDA and comparative bar charts for La Liga 2020/21."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

OUT = Path("data/processed")
FIGS = Path("outputs")
FIGS.mkdir(parents=True, exist_ok=True)

def main():
    df = pd.read_csv(OUT / "laliga_team_tactics.csv", encoding="utf-8-sig")
    sns.set_theme(style="whitegrid")

    # 1. Attacking Threat (xG vs Shots)
    plt.figure(figsize=(10, 6))
    df_sorted = df.sort_values("avg_xg", ascending=False)
    sns.barplot(data=df_sorted, x="avg_xg", y="team", palette="viridis")
    plt.title("Attacking Threat: Average xG per Match (La Liga 2020/21)")
    plt.xlabel("Average Expected Goals (xG)")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(FIGS / "attacking_threat.png")

    # 2. Pressing Intensity (High Pressures)
    plt.figure(figsize=(10, 6))
    df_sorted_press = df.sort_values("avg_high_pressures", ascending=False)
    sns.barplot(data=df_sorted_press, x="avg_high_pressures", y="team", palette="magma")
    plt.title("High Pressing: Pressures in Attacking Third per Match")
    plt.xlabel("Avg High Pressures")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(FIGS / "high_pressing.png")

    # 3. Possession Efficiency (Passes vs Completion %)
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x="avg_passes", y="pass_completion", size="avg_xg", hue="team", legend=False)
    for i, row in df.iterrows():
        plt.text(row["avg_passes"]+5, row["pass_completion"], row["team"], fontsize=9, alpha=0.7)
    plt.title("Possession Profile: Volume vs accuracy (Bubble = xG)")
    plt.xlabel("Avg Passes per Match")
    plt.ylabel("Pass Completion %")
    plt.tight_layout()
    plt.savefig(FIGS / "possession_profile.png")

    print(f"Generated 3 tactical EDA charts in {FIGS}/")

if __name__ == "__main__":
    main()
