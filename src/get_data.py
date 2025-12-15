import requests
from bs4 import BeautifulSoup
import csv
import os

URL = "https://stardewvalleywiki.com/Weapons"

def scrape_weapons(output_dir: str) -> None:
    """
    Scrape weapon tables from the Stardew Valley Wiki and save raw data to CSV.

    Parameters:
        output_path (str): File path where the raw CSV data will be saved.

    Returns:
        None
    """

    
    # create the output directory (instead of a single csv file)
    os.makedirs(output_dir, exist_ok=True)

    # request data from the url
    response = requests.get(URL)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # find all tables on the page, including useless tables
    tables = soup.find_all("table", {"class": "wikitable"})

    table_count = 0  # count how many tables have been saved

    for table in tables:
        rows = table.find_all("tr")

        extracted_rows = []    # store both header and data rows
        header_found = False   # track whether header has been captured

        for row in rows:
            cells_th = row.find_all("th")
            cells_td = row.find_all("td")

            # this row has header cells
            if cells_th and not header_found:
                header_found = True
                header = [c.get_text(strip=True) for c in cells_th]
                extracted_rows.append(header)

            elif cells_td:
                cols = [c.get_text(strip=True) for c in cells_td]
                if len(cols) > 0:
                    extracted_rows.append(cols)

        # skip empty tables
        if len(extracted_rows) == 0:
            continue

        # create file name for each table: table_0.csv, table_1.csv, ...
        table_filename = f"table_{table_count}.csv"
        output_path = os.path.join(output_dir, table_filename)

        # write this table to its own CSV file
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(extracted_rows)

        print(f"Success! Table saved to: {output_path}")
        table_count += 1

    print("All tables saved.")

if __name__ == "__main__":
    scrape_weapons("data/raw/")
