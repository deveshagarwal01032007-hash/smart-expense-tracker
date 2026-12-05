import csv
import datetime as dt
from pathlib import Path
from sqlalchemy.orm import Session
from backend import models
from backend.database import Base, SessionLocal, engine

ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLE_CSV = ROOT_DIR / "ml" / "transactions_sample.csv"


def seed_database_if_empty(db: Session) -> int:
    existing_count = db.query(models.Transaction).count()
    if existing_count > 0 or not SAMPLE_CSV.exists():
        return 0

    transactions = []
    with SAMPLE_CSV.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            transactions.append(
                models.Transaction(
                    date=dt.date.fromisoformat(row["date"]),
                    description=row["description"],
                    amount=float(row["amount"]),
                    category=row["category"],
                    confidence=None,
                    is_auto_categorized=True,
                )
            )

    db.add_all(transactions)
    db.commit()
    return len(transactions)


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        inserted = seed_database_if_empty(session)
        total = session.query(models.Transaction).count()
        print(f"Seeded {inserted} new rows. Total transactions in DB: {total}")