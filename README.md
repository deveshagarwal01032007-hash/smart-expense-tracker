# Smart Expense Tracker & Budget Forecaster

An end-to-end full-stack machine learning web application that automatically categorizes messy bank/UPI transaction descriptions using NLP and forecasts month-end spending.

## Features
- **NLP Auto-Categorization:** Classifies noisy transaction text (e.g., `UPI/ZOMATO ORDER 99812`, `PAYTM*INDIGO`) into 7 categories with live confidence scores using Word + Character n-gram TF-IDF and Logistic Regression.
- **Live AI Preview:** Predicts the expense category in real time as you type in the UI before saving.
- **ML Spend Forecaster:** Uses Ridge Regression trained on chronological complete-month snapshots to project total month-end spending and expected remaining spend.
- **Interactive Dashboard:** Displays KPI cards, monthly spending trend bar chart, category breakdown donut chart, bulk bank CSV import, live search/filtering, and inline manual category overrides.
- **REST API & Persistence:** FastAPI backend with Pydantic validation, SQLAlchemy ORM, and SQLite database seeding.

## Tech Stack
- **Machine Learning & NLP:** Python, scikit-learn, pandas, joblib
- **Backend:** FastAPI, Uvicorn, SQLAlchemy, SQLite, Pydantic
- **Frontend:** React (Vite), Tailwind CSS, Recharts, Lucide Icons

## Project Structure
```text
smart-expense-tracker/
├── ml/
│   ├── generate_data.py          # Synthetic noisy bank/UPI transaction generator
│   ├── train_categorizer.py      # TF-IDF (word + char_wb) + LogisticRegression pipeline
│   ├── train_forecaster.py       # Time-split Ridge Regression spend forecaster
│   ├── transactions_sample.csv   # 1,200 generated sample transactions
│   ├── categorizer_model.joblib  # Saved NLP pipeline
│   └── forecaster_model.joblib   # Saved spend forecaster pipeline
├── backend/
│   ├── database.py               # SQLite engine & session management
│   ├── models.py                 # SQLAlchemy Transaction table
│   ├── schemas.py                # Pydantic request/response schemas
│   ├── ml_service.py             # Cached ML inference helpers
│   ├── seed.py                   # Idempotent sample data seeder
│   └── main.py                   # FastAPI app, CORS & REST endpoints
├── frontend/
│   └── src/
│       ├── api.js                # Fetch client for FastAPI
│       ├── App.jsx               # Main dashboard layout & state
│       └── components/           # KpiCards, AddExpenseCard, ChartsSection, TransactionsTable
└── requirements.txt
