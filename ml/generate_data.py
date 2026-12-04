import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

random.seed(42)

CATEGORIES = {
    "Food & Dining": {
        "merchants": [
            "SWIGGY", "ZOMATO", "STARBUCKS", "DOMINOS PIZZA", "MCDONALDS",
            "KFC", "CAFE COFFEE DAY", "CHAI POINT", "BURGER KING", "HALDIRAMS",
            "BARBEQUE NATION", "SUBWAY", "PIZZA HUT", "DARSHINI TIFFIN"
        ],
        "amount_range": (80, 1800),
    },
    "Groceries": {
        "merchants": [
            "BIGBASKET", "BLINKIT", "ZEPTO", "DMART", "RELIANCE FRESH",
            "SWIGGY INSTAMART", "NATURES BASKET", "MORE SUPERMARKET", "SPENCERS",
            "MILK BASKET", "MOTHER DAIRY", "FRESH VEGETABLE MART"
        ],
        "amount_range": (150, 3500),
    },
    "Transport": {
        "merchants": [
            "UBER INDIA", "OLA CABS", "RAPIDO", "METRO RAIL", "INDIAN OIL",
            "HP PETROL PUMP", "BHARAT PETROLEUM", "IRCTC RAIL", "INDIGO AIRLINES",
            "FASTAG RECHARGE", "BMTC BUS", "REDBUS"
        ],
        "amount_range": (50, 4500),
    },
    "Shopping": {
        "merchants": [
            "AMAZON INDIA", "AMZN MKTP", "FLIPKART", "MYNTRA", "AJIO",
            "ZARA", "DECATHLON", "CROMA ELECTRONICS", "NYKAA", "MEESHO",
            "NIKE STORE", "UNIQLO", "APPLE STORE"
        ],
        "amount_range": (300, 9000),
    },
    "Bills & Utilities": {
        "merchants": [
            "AIRTEL PREPAID", "JIO FIBER", "BESCOM ELECTRICITY", "TATA POWER",
            "ACT FIBERNET", "INDANE GAS", "RENT PAYMENT", "WATER BOARD BILL",
            "VODAFONE IDEA", "MAINTENANCE SOCIETY", "BROADBAND BILL"
        ],
        "amount_range": (250, 15000),
    },
    "Entertainment": {
        "merchants": [
            "NETFLIX", "SPOTIFY", "AMAZON PRIME", "BOOKMYSHOW", "PVR CINEMAS",
            "INOX MOVIES", "HOTSTAR DISNEY", "STEAM GAMES", "PLAYSTATION STORE",
            "YOUTUBE PREMIUM"
        ],
        "amount_range": (150, 1500),
    },
    "Health & Fitness": {
        "merchants": [
            "APOLLO PHARMACY", "1MG TATA", "PHARMEASY", "CULT FIT", "MEDPLUS",
            "DR LAL PATHLABS", "MAX HOSPITAL", "GOLD GYM", "LENSKART",
            "PRACTO CONSULT"
        ],
        "amount_range": (200, 4000),
    },
}

PREFIXES = ["UPI/", "POS ", "PAYTM*", "GPAY-", "VISA ", "IMPS/", "DEBIT ", ""]
SUFFIXES = [" ORDER", " TXN", " PAY", " INDIA", " BLR", " DEL", " MUM", ""]


def make_noisy_description(merchant: str) -> str:
    prefix = random.choice(PREFIXES)
    suffix = random.choice(SUFFIXES)
    ref_num = f" {random.randint(1000, 99999)}" if random.random() > 0.35 else ""
    text = f"{prefix}{merchant}{suffix}{ref_num}".strip()
    # Randomly vary casing to simulate messy real-world bank text
    return random.choice([text, text.lower(), text.title()])


def generate_transactions(num_rows: int = 1200) -> pd.DataFrame:
    end_date = datetime.today()
    start_date = end_date - timedelta(days=180)
    rows = []

    for _ in range(num_rows):
        category = random.choice(list(CATEGORIES.keys()))
        info = CATEGORIES[category]
        merchant = random.choice(info["merchants"])
        description = make_noisy_description(merchant)
        low, high = info["amount_range"]
        amount = round(random.uniform(low, high), 2)
        random_days = random.randint(0, 180)
        tx_date = (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")

        rows.append({
            "date": tx_date,
            "description": description,
            "amount": amount,
            "category": category,
        })

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    return df


if __name__ == "__main__":
    output_path = Path(__file__).resolve().parent / "transactions_sample.csv"
    df = generate_transactions(1200)
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} transactions to {output_path}\n")
    print("Sample rows:")
    print(df.head(8).to_string(index=False))
    print("\nCategory counts:")
    print(df["category"].value_counts())