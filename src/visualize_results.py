import os
import matplotlib.pyplot as plt

# use analysis results
from run_analysis import (
    load_data,
    average_damage_by_type,
    damage_distribution_by_type,
    purchase_price_vs_average_damage,
    expected_vs_average_damage,
    compute_expected_damage,
)

OUTPUT_DIR = "results"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# Figure 1: Average damage by weapon type bar chart

def plot_average_damage_by_type() -> None:
    """
    Generate and save a bar chart showing average damage by weapon type.

    Returns:
        None
    """

    df = load_data()
    avg_damage = average_damage_by_type(df)

    plt.figure(figsize=(8, 5))
    plt.bar(avg_damage.index, avg_damage.values)
    plt.title("Average Damage by Weapon Type")
    plt.xlabel("Weapon Type")
    plt.ylabel("Average Damage")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "1_avg_damage_by_type.png"))
    plt.close()

# Figure 2: Damage distribution by weapon type box plot

def plot_damage_distribution_by_type() -> None:
    """
    Generate and save a box plot illustrating the distribution
    of average damage across weapon types.

    Returns:
        None
    """

    df = load_data()
    dist_data = damage_distribution_by_type(df)

    weapon_types = dist_data["weapon_type"].unique()
    data = [
        dist_data[dist_data["weapon_type"] == wt]["average_damage"]
        for wt in weapon_types
    ]

    plt.figure(figsize=(8, 5))
    plt.boxplot(data, labels=weapon_types)
    plt.title("Damage Distribution by Weapon Type")
    plt.xlabel("Weapon Type")
    plt.ylabel("Average Damage")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "2_damage_distribution_by_type.png"))
    plt.close()


# Figure 3: Purchase price vs average damage scatter

def plot_price_vs_average_damage() -> None:
    """
    Generate and save a scatter plot of purchase price versus average damage.

    Returns:
        None
    """

    df = load_data()
    price_damage = purchase_price_vs_average_damage(df)

    plt.figure(figsize=(8, 5))
    plt.scatter(
        price_damage["purchase_price"],
        price_damage["average_damage"],
        alpha=0.7,
    )
    plt.title("Purchase Price vs Average Damage")
    plt.xlabel("Purchase Price")
    plt.ylabel("Average Damage")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "3_price_vs_average_damage.png"))
    plt.close()


# Figure 4: Expected damage vs average damage scatter

def plot_expected_vs_average_damage() -> None:
    """
    Generate and save a scatter plot comparing expected damage
    and average damage, including a y = x reference line.

    Returns:
        None
    """

    df = load_data()
    compare_data = expected_vs_average_damage(df)

    plt.figure(figsize=(8, 5))
    plt.scatter(
        compare_data["average_damage"],
        compare_data["expected_damage"],
        alpha=0.7,
    )
    # add y = x reference line
    min_val = min(
        compare_data["average_damage"].min(),
        compare_data["expected_damage"].min(),
    )
    max_val = max(
        compare_data["average_damage"].max(),
        compare_data["expected_damage"].max(),
    )
    plt.plot([min_val, max_val], [min_val, max_val], "r--", label="y = x")


    plt.title("Expected Damage vs Average Damage")
    plt.xlabel("Average Damage")
    plt.ylabel("Expected Damage")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "4_expected_vs_average_damage.png"))
    plt.close()


# Figure 5: Visual clustering (expected damage vs purchase price)

def plot_clustering_expected_damage_vs_price() -> None:
    """
    Generate and save a scatter plot visualizing weapon clustering
    in performance space defined by expected damage and purchase price.

    Returns:
        None
    """

    df = load_data()
    df_expected = compute_expected_damage(df)

    plt.figure(figsize=(8, 5))
    plt.scatter(
        df_expected["purchase_price"],
        df_expected["expected_damage"],
        alpha=0.7,
    )
    plt.title("Weapon Clustering in Performance Space")
    plt.xlabel("Purchase Price")
    plt.ylabel("Expected Damage")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "5_clustering_expected_damage_vs_price.png"))
    plt.close()

# Figure 6: purchase vs average damage and expected damage

def plot_price_vs_avg_and_expected_damage() -> None:
    """
    Generate and save a scatter plot showing purchase price versus
    both average damage and expected damage.

    Returns:
        None
    """

    df = load_data()
    df_expected = compute_expected_damage(df)

    plt.figure(figsize=(8, 5))

    # Average damage (blue)
    plt.scatter(
        df_expected["purchase_price"],
        df_expected["average_damage"],
        color="blue",
        alpha=0.6,
        label="Average Damage",
    )

    # Expected damage (red)
    plt.scatter(
        df_expected["purchase_price"],
        df_expected["expected_damage"],
        color="red",
        alpha=0.6,
        label="Expected Damage",
    )

    plt.title("Purchase Price vs Average and Expected Damage")
    plt.xlabel("Purchase Price")
    plt.ylabel("Damage")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "6_price_vs_avg_and_expected_damage.png"))
    plt.close()



def main() -> None:
    """
    Generate and save all visualizations for the project.

    Returns:
        None
    """

    plot_average_damage_by_type()
    plot_damage_distribution_by_type()
    plot_price_vs_average_damage()
    plot_expected_vs_average_damage()
    plot_clustering_expected_damage_vs_price()
    plot_price_vs_avg_and_expected_damage()


if __name__ == "__main__":
    main()
