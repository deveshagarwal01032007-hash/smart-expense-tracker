import csv
import datetime as dt
import io
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.database import Base, SessionLocal, engine, get_db
from backend.ml_service import (
    get_categorizer,
    get_forecaster,
    predict_category,
    predict_month_end_spend,
)
from backend.seed import seed_database_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_database_if_empty(db)
    # Pre-load both ML models into memory
    get_categorizer()
    get_forecaster()
    yield


app = FastAPI(
    title="Smart Expense Tracker API",
    description="REST API with NLP auto-categorization and monthly spend forecasting",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow our upcoming React (Vite) frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CategoryPredictRequest(BaseModel):
    description: str = Field(..., min_length=1, max_length=255)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/predict-category", response_model=schemas.CategoryPrediction)
def preview_category(payload: CategoryPredictRequest):
    """Live NLP prediction endpoint (does not save to DB)."""
    return predict_category(payload.description)


@app.get("/transactions", response_model=list[schemas.TransactionResponse])
def list_transactions(
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(models.Transaction)

    if category and category != "All":
        query = query.filter(models.Transaction.category == category)
    if search:
        query = query.filter(models.Transaction.description.ilike(f"%{search}%"))

    return (
        query.order_by(models.Transaction.date.desc(), models.Transaction.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@app.post("/transactions", response_model=schemas.TransactionResponse, status_code=201)
def create_transaction(
    payload: schemas.TransactionCreate,
    db: Session = Depends(get_db),
):
    """Creates a transaction. If category is omitted, the NLP model predicts it."""
    if payload.category and payload.category.strip():
        chosen_category = payload.category.strip()
        confidence = None
        is_auto = False
    else:
        prediction = predict_category(payload.description)
        chosen_category = prediction["predicted_category"]
        confidence = prediction["confidence"]
        is_auto = True

    tx = models.Transaction(
        date=payload.date,
        description=payload.description.strip(),
        amount=payload.amount,
        category=chosen_category,
        confidence=confidence,
        is_auto_categorized=is_auto,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


@app.put("/transactions/{transaction_id}", response_model=schemas.TransactionResponse)
def update_transaction(
    transaction_id: int,
    payload: schemas.TransactionUpdate,
    db: Session = Depends(get_db),
):
    tx = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if payload.date is not None:
        tx.date = payload.date
    if payload.description is not None:
        tx.description = payload.description.strip()
    if payload.amount is not None:
        tx.amount = payload.amount
    if payload.category is not None:
        tx.category = payload.category.strip()
        tx.is_auto_categorized = False
        tx.confidence = None

    db.commit()
    db.refresh(tx)
    return tx


@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    tx = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    db.delete(tx)
    db.commit()
    return {"message": "Transaction deleted", "id": transaction_id}


@app.post("/transactions/upload-csv")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Bulk-imports transactions from a CSV (columns: date, description, amount, optional category)."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    raw_bytes = await file.read()
    text = raw_bytes.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    required_cols = {"date", "description", "amount"}
    if not reader.fieldnames or not required_cols.issubset(set(reader.fieldnames)):
        raise HTTPException(
            status_code=400,
            detail="CSV must contain columns: date, description, amount",
        )

    new_rows = []
    for i, row in enumerate(reader, start=2):
        try:
            tx_date = dt.date.fromisoformat(row["date"].strip())
            desc = row["description"].strip()
            amount = float(row["amount"])
            if not desc or amount <= 0:
                raise ValueError("Invalid description or amount")
        except Exception:
            raise HTTPException(status_code=400, detail=f"Invalid data on CSV row {i}")

        raw_cat = (row.get("category") or "").strip()
        if raw_cat:
            cat, conf, is_auto = raw_cat, None, False
        else:
            pred = predict_category(desc)
            cat, conf, is_auto = pred["predicted_category"], pred["confidence"], True

        new_rows.append(
            models.Transaction(
                date=tx_date,
                description=desc,
                amount=amount,
                category=cat,
                confidence=conf,
                is_auto_categorized=is_auto,
            )
        )

    db.add_all(new_rows)
    db.commit()
    return {"inserted": len(new_rows)}


@app.get("/analytics/summary")
def analytics_summary(db: Session = Depends(get_db)):
    total_spend = db.query(func.coalesce(func.sum(models.Transaction.amount), 0.0)).scalar()
    total_count = db.query(func.count(models.Transaction.id)).scalar()

    cat_rows = (
        db.query(
            models.Transaction.category,
            func.sum(models.Transaction.amount).label("total"),
            func.count(models.Transaction.id).label("count"),
        )
        .group_by(models.Transaction.category)
        .order_by(func.sum(models.Transaction.amount).desc())
        .all()
    )

    month_expr = func.strftime("%Y-%m", models.Transaction.date)
    month_rows = (
        db.query(
            month_expr.label("month"),
            func.sum(models.Transaction.amount).label("total"),
            func.count(models.Transaction.id).label("count"),
        )
        .group_by(month_expr)
        .order_by(month_expr.asc())
        .all()
    )

    return {
        "total_spend": round(float(total_spend), 2),
        "total_transactions": int(total_count),
        "category_breakdown": [
            {
                "category": row.category,
                "total": round(float(row.total), 2),
                "count": int(row.count),
            }
            for row in cat_rows
        ],
        "monthly_trend": [
            {
                "month": row.month,
                "total": round(float(row.total), 2),
                "count": int(row.count),
            }
            for row in month_rows
        ],
    }


@app.get("/analytics/forecast", response_model=schemas.ForecastResponse)
def analytics_forecast(db: Session = Depends(get_db)):
    today = dt.date.today()
    month_start = today.replace(day=1)

    month_txs = (
        db.query(models.Transaction)
        .filter(models.Transaction.date >= month_start, models.Transaction.date <= today)
        .all()
    )

    spent_so_far = sum(tx.amount for tx in month_txs)
    tx_count = len(month_txs)

    return predict_month_end_spend(
        year=today.year,
        month=today.month,
        day_of_month=today.day,
        cumulative_spend=spent_so_far,
        tx_count=tx_count,
    )