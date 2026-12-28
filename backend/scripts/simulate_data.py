from datetime import datetime, timedelta
from pathlib import Path
import random

import pandas as pd

SECURITIES = [
    "AM93THG", "UKS623JA", "US847X29", "IND442PL", "DEU901XX",
    "JPN302YY", "FRA115ZZ", "CAN889AA", "AUS551BB", "BRA221CC",
]
VENDORS = ["Moody's", "S&P", "Fitch"]
EXCHANGES = ["NSE", "LSE", "NYSE", "BSE", "DAX"]

MOODYS_RATINGS = [
    "Aaa", "Aa1", "Aa2", "Aa3", "A1", "A2", "A3",
    "Baa1", "Baa2", "Baa3", "Ba1", "Ba2", "B1", "B2",
]
SP_FITCH_RATINGS = [
    "AAA", "AA+", "AA", "AA-", "A+", "A", "A-",
    "BBB+", "BBB", "BBB-", "BB+", "BB", "B+", "B",
]

VENDOR_FILENAMES = {
    "Moody's": "moodys.csv",
    "S&P": "sp.csv",
    "Fitch": "fitch.csv",
}


def generate_random_data(num_records: int = 60) -> pd.DataFrame:
    data = []
    start_date = datetime(2024, 1, 1)

    for _ in range(num_records):
        sec = random.choice(SECURITIES)
        vendor = random.choice(VENDORS)
        ex = random.choice(EXCHANGES)
        date = start_date + timedelta(days=random.randint(0, 300))
        rating = random.choice(MOODYS_RATINGS if vendor == "Moody's" else SP_FITCH_RATINGS)

        data.append({
            "SecurityId": sec,
            "VendorCode": vendor,
            "RatingType": "Long Term",
            "ExchangeCode": ex,
            "RatingDate": date.strftime("%Y-%m-%d"),
            "RatingCode": rating,
        })

    return pd.DataFrame(data)


def simulate_anomaly() -> pd.DataFrame:
    return pd.DataFrame([
        {"SecurityId": "AM93THG", "VendorCode": "Moody's", "RatingType": "Long Term", "ExchangeCode": "NSE", "RatingDate": "2024-11-01", "RatingCode": "Aaa"},
        {"SecurityId": "AM93THG", "VendorCode": "S&P", "RatingType": "Long Term", "ExchangeCode": "NSE", "RatingDate": "2024-11-01", "RatingCode": "B-"},
        {"SecurityId": "AM93THG", "VendorCode": "Fitch", "RatingType": "Long Term", "ExchangeCode": "NSE", "RatingDate": "2024-11-01", "RatingCode": "C"},
    ])


if __name__ == "__main__":
    raw_dir = Path(__file__).resolve().parents[1] / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    df = pd.concat([generate_random_data(60), simulate_anomaly()], ignore_index=True)

    for vendor in VENDORS:
        vendor_df = df[df["VendorCode"] == vendor]
        path = raw_dir / VENDOR_FILENAMES[vendor]
        vendor_df.to_csv(path, index=False)
        print(f"Generated {len(vendor_df)} records for {vendor} -> {path}")
