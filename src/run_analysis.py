import pandas as pd

DATA_PATH = "data/processed/weapons_cleaned_step4.csv"


# useful functions

def load_data() -> pd.DataFrame:
    """
    Load the finalized cleaned weapon dataset from disk.

    Returns:
        pd.DataFrame: Cleaned weapon dataset used for analysis.
    """

    return pd.read_csv(DATA_PATH)

def count_weapon_types(df: pd.DataFrame) -> pd.Series:
    """
    Count the number of weapons in each weapon type.

    Parameters:
        df (pd.DataFrame): Weapon dataset.

    Returns:
        pd.Series: Counts of weapons grouped by weapon type.
    """

    return df["weapon_type"].value_counts()

# Analysis 1: Average damage by weapon type

def average_damage_by_type(df: pd.DataFrame) -> pd.Series:
    """
    Compute the mean average damage for each weapon type.

    Parameters:
        df (pd.DataFrame): Weapon dataset.

    Returns:
        pd.Series: Average damage indexed by weapon type.
    """

    result = (
        df.groupby("weapon_type")["average_damage"].mean().sort_values(ascending=False)
    )
    return result

# Analysis 2: Purchase price vs average damage

def purchase_price_vs_average_damage(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract purchase price and average damage data for comparison.

    Parameters:
        df (pd.DataFrame): Weapon dataset.

    Returns:
        pd.DataFrame: Subset of data containing weapon type,
        purchase price, and average damage.
    """

    result = df[["weapon_type", "purchase_price", "average_damage"]].dropna()
    return result

# Analysis 3: Top N weapons by average damage

def top_weapons_by_average_damage(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
    Identify the top N weapons ranked by average damage.

    Parameters:
        df (pd.DataFrame): Weapon dataset.
        n (int): Number of top weapons to return.

    Returns:
        pd.DataFrame: Top N weapons sorted by average damage.
    """
    result = (
        df[["weapon_id", "name", "weapon_type", "average_damage"]]
        .dropna(subset=["average_damage"])
        .sort_values("average_damage", ascending=False)
        .head(n)
    )
    return result

# Analysis 4: Damage distribution by weapon type

def damage_distribution_by_type(df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare damage data grouped by weapon type for distribution analysis.

    Parameters:
        df (pd.DataFrame): Weapon dataset.

    Returns:
        pd.DataFrame: Weapon type and average damage values.
    """


    result = df[["weapon_type", "average_damage"]].dropna()
    return result

# Analysis 5: Expected damage (game-mechanic aware metric)

def compute_expected_damage(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute expected damage by incorporating critical strike mechanics.

    Parameters:
        df (pd.DataFrame): Weapon dataset.

    Returns:
        pd.DataFrame: Dataset with an added expected_damage column.
    """

    
    # In Stardew Valley, a critical strike is equal to 3x normal damage.
    # expected_damage = average_damage * (1 - critical_strike_chance)
    #                  + average_damage * 3 * critical_strike_chance
    #                 = average_damage * (1 + 2 * critical_strike_chance)
    
    result = df.copy()
    result["expected_damage"] = (
        result["average_damage"] * (1 + 2 * result["critical_strike_chance"])
    )
    return result

# Analysis 6: Expected damage vs average damage

def expected_vs_average_damage(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compare average damage and expected damage for each weapon.

    Parameters:
        df (pd.DataFrame): Weapon dataset.

    Returns:
        pd.DataFrame: Weapon performance data including both damage metrics.
    """


    df_with_expected = compute_expected_damage(df)

    result = df_with_expected[
        [
            "weapon_id",
            "name",
            "weapon_type",
            "average_damage",
            "expected_damage",
            "critical_strike_chance",
        ]
    ].dropna()
    return result


def main() -> None:
    """
    Execute all analysis functions and print summary results
    for validation and inspection.

    Returns:
        None
    """

    df = load_data()
    weapon_counts = count_weapon_types(df)

    # Analysis 1
    avg_damage_by_type = average_damage_by_type(df)

    # Analysis 2
    price_damage = purchase_price_vs_average_damage(df)

    # Analysis 3
    top_weapons = top_weapons_by_average_damage(df)

    # Analysis 4
    damage_dist = damage_distribution_by_type(df)

    # Analysis 5
    df_expected = compute_expected_damage(df)

    # Analysis 6
    expected_vs_avg = expected_vs_average_damage(df)


    print("Weapon counts by type:")
    print(weapon_counts)

    print("\nAverage damage by weapon type:")
    print(avg_damage_by_type)

    print("\nPurchase price vs average damage (first 10 rows):")
    print(price_damage.head(10))

    print("\nTop weapons by average damage:")
    print(top_weapons)

    print("\nDamage distribution data (first 10 rows):")
    print(damage_dist.head(10))

    print("\nExpected damage (first 10 rows):")
    print(
        df_expected[
            ["weapon_id", "name", "average_damage", "critical_strike_chance", "expected_damage"]
        ].head(10)
    )

    print("\nAnalysis 6: Expected damage vs average damage (first 10 rows):")
    print(
        expected_vs_avg[
            [
                "weapon_id",
                "name",
                "weapon_type",
                "average_damage",
                "expected_damage",
            ]
        ].head(10)
    )


if __name__ == "__main__":
    main()
