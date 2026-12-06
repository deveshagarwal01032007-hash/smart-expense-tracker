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
```

## API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Server health check |
| `POST` | `/predict-category` | Live NLP category & confidence prediction |
| `GET` | `/transactions` | List, search, and filter transactions |
| `POST` | `/transactions` | Add expense (auto-categorizes if category omitted) |
| `PUT` | `/transactions/{id}` | Update transaction or override AI category |
| `DELETE` | `/transactions/{id}` | Delete a transaction |
| `POST` | `/transactions/upload-csv` | Bulk-import & auto-categorize a bank CSV |
| `GET` | `/analytics/summary` | Total spend, category breakdown, and monthly trends |
| `GET` | `/analytics/forecast` | Live ML month-end spend projection |

## How to Run Locally

### 1. Backend Setup
```bash
git clone https://github.com/deveshagarwal01032007-hash/smart-expense-tracker.git
cd smart-expense-tracker

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn backend.main:app --reload
```
The API and interactive Swagger UI will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup
Open a second terminal:
```bash
cd smart-expense-tracker/frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. (Optional) Retrain ML Models
```bash
python ml/generate_data.py
python ml/train_categorizer.py
python ml/train_forecaster.py
```
