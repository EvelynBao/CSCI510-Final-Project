import csv
import os
import re

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
STEP1_OUTPUT = os.path.join(PROCESSED_DIR, "weapons_cleaned_step1.csv")
STEP2_OUTPUT = os.path.join(PROCESSED_DIR, "weapons_cleaned_step2.csv")
STEP3_OUTPUT = os.path.join(PROCESSED_DIR, "weapons_cleaned_step3.csv")
STEP4_OUTPUT = os.path.join(PROCESSED_DIR, "weapons_cleaned_step4.csv")


# Step 1: Merge the 3 useful tables into a single dataset

def step1_merge_tables() -> None:
    """
    Merge the three useful raw weapon tables into a single dataset.

    Returns:
        None
    """

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    cleaned_rows = []
    final_header = None

    useful_tables = {
        "table_1.csv": "sword",
        "table_2.csv": "dagger",
        "table_3.csv": "club"
    }

    for filename, weapon_type in useful_tables.items():
        file_path = os.path.join(RAW_DIR, filename)

        # read CSV 
        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            rows = list(reader)

        # first row is header
        header = rows[0]
        data_rows = rows[1:]

        # save header + add weapon_type column
        if final_header is None:
            final_header = header + ["weapon_type"]

        # append data rows
        for row in data_rows:
            cleaned_rows.append(row + [weapon_type])

        print(f"Processed table: {filename}")

    # write final merged table to Step 1 output file
    with open(STEP1_OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(final_header)
        writer.writerows(cleaned_rows)

    print(f"Step 1 complete. Output saved to: {STEP1_OUTPUT}")


# Step 2: Remove useless columns and clean textual fields

def step2_clean_text() -> None:
    """
    Clean textual fields and remove irrelevant columns from the merged dataset.

    Returns:
        None
    """

    with open(STEP1_OUTPUT, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = rows[0]
    data_rows = rows[1:]

    # remove useless columns
    columns_to_remove = {"image", "description", "location"}

    # Determine which indexes should be removed
    remove_indexes = [i for i, col in enumerate(header) if col.lower() in columns_to_remove]
    new_header = [col for i, col in enumerate(header) if i not in remove_indexes]
    cleaned_rows = []

    for row in data_rows:
        new_row = []

        for i, cell in enumerate(row):
            # Skip removed columns
            if i in remove_indexes:
                continue
            clean = cell

            # data-sort-value="250">250g
            if "data-sort-value" in clean:
                # Take everything after the last ">"
                if ">" in clean:
                    clean = clean.split(">")[-1]

            # remove common HTML leftover and whitespace
            clean = clean.replace("\xa0", " ")
            clean = clean.replace("&nbsp;", " ")
            clean = clean.replace("\n", " ")
            clean = " ".join(clean.split()).strip()

            # normalize Unicode dashes
            clean = clean.replace("—", "-")
            clean = clean.replace("–", "-")

            # convert price-like strings like "1,500g" to int
            tmp = clean.replace(",", "").replace("g", "").strip()
            if tmp.isdigit():  
                clean = int(tmp)

            new_row.append(clean)

        cleaned_rows.append(new_row)

    os.makedirs("data/processed", exist_ok=True)

    with open(STEP2_OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(new_header)
        writer.writerows(cleaned_rows)

    print(f"Step 2 complete. Output saved to: {STEP2_OUTPUT}")


# Step 3: Extract min/max damage and compute average damage
#         Convert 'N/A' to empty string

def step3_extract_damage() -> None:
    """
    Extract numeric min/max damage values and compute average damage.

    Returns:
        None
    """


    # read Step 2 cleaned file
    with open(STEP2_OUTPUT, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = rows[0]
    data_rows = rows[1:]

    # replace "N/A" with empty string in all rows
    clean_data = []
    for row in data_rows:
        clean_row = [("" if str(cell).strip().upper() == "N/A" else cell) for cell in row]
        clean_data.append(clean_row)

    # find damage column index
    damage_col = None
    for i, col in enumerate(header):
        if col.lower() == "damage":
            damage_col = i
            break

    if damage_col is None:
        raise ValueError("Damage column not found in the table.")

    # create new header by inserting min/max/avg *right after* Damage
    new_header = (
        header[: damage_col + 1]
        + ["min_damage", "max_damage", "average_damage"]
        + header[damage_col + 1 :]
    )

    cleaned_rows = []

    for row in clean_data:
        raw_damage = row[damage_col] if damage_col < len(row) else ""
        min_damage = ""
        max_damage = ""
        average_damage = ""

        if isinstance(raw_damage, str):
            dmg = raw_damage.replace(" ", "")
            if "-" in dmg:
                parts = dmg.split("-")
                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                    min_damage = int(parts[0])
                    max_damage = int(parts[1])
                    average_damage = (min_damage + max_damage) / 2

            elif dmg.isdigit():
                min_damage = int(dmg)
                max_damage = int(dmg)
                average_damage = min_damage

        # incert three damage values after damage column
        new_row = (
            row[: damage_col + 1]
            + [min_damage, max_damage, average_damage]
            + row[damage_col + 1 :]
        )
        cleaned_rows.append(new_row)

    os.makedirs("data/processed", exist_ok=True)
    with open(STEP3_OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(new_header)
        writer.writerows(cleaned_rows)

    print(f"Step 3 complete. Output saved to: {STEP3_OUTPUT}")



# Step 4: Add weapon_id as the first column
#         Normalize column names (lowercase and underscores)

def normalize_header(name: str) -> str:
    """
    Normalize a column header by converting it to lowercase, replacing spaces with underscores, and removing non-alphanumeric characters.

    Parameters:
        name (str): Original column name.

    Returns:
        str: Normalized column name suitable for analysis.
    """

    name = name.strip().lower()
    name = name.replace(" ", "_")
    name = re.sub(r"[^a-z0-9_]", "", name)
    return name

def step4_finalize_structure() -> None:
    """
    Finalize the cleaned dataset structure.

    This step normalizes all column names, adds a unique weapon_id
    as the first column, and saves the finalized dataset for analysis.

    Returns:
        None
    """

    # read Step 3 output
    with open(STEP3_OUTPUT, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = rows[0]
    data_rows = rows[1:]

    # normalize headers
    normalized_header = [normalize_header(col) for col in header]

    # add weapon_id as the first column
    final_header = ["weapon_id"] + normalized_header

    final_rows = []
    for idx, row in enumerate(data_rows, start=1):
        final_row = [idx] + row
        final_rows.append(final_row)

    os.makedirs("data/processed", exist_ok=True)
    with open(STEP4_OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(final_header)
        writer.writerows(final_rows)

    print(f"Step 4 complete. Output saved to: {STEP4_OUTPUT}")

if __name__ == "__main__":
    step1_merge_tables()
    step2_clean_text()
    step3_extract_damage()
    step4_finalize_structure()
