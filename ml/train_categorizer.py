from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline


def build_pipeline() -> Pipeline:
    features = FeatureUnion(
        transformer_list=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    token_pattern=r"[a-zA-Z]{2,}",
                    ngram_range=(1, 2),
                    min_df=2,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=3,
                ),
            ),
        ]
    )

    return Pipeline(
        steps=[
            ("features", features),
            ("classifier", LogisticRegression(max_iter=1000, C=2.0, random_state=42)),
        ]
    )


def main():
    ml_dir = Path(__file__).resolve().parent
    data_path = ml_dir / "transactions_sample.csv"
    model_path = ml_dir / "categorizer_model.joblib"

    df = pd.read_csv(data_path)
    X = df["description"]
    y = df["category"]

    # Stratify keeps category percentages balanced in both train and test splits
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = build_pipeline()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Test Accuracy: {acc:.2%}\n")
    print("Classification Report:")
    print(classification_report(y_test, y_pred))

    joblib.dump(model, model_path)
    print(f"Saved trained NLP model to: {model_path}\n")

    # Sanity-check on brand-new unseen transaction strings
    sample_inputs = [
        "UPI/ZOMATO ORDER 99812",
        "Uber ride to airport",
        "BESCOM monthly electricity bill",
        "Bought running shoes on Myntra",
        "Netflix monthly subscription",
        "Apollo pharmacy medicines 4421",
        "Blinkit groceries order",
    ]
    print("--- Live Sanity Check ---")
    preds = model.predict(sample_inputs)
    probs = model.predict_proba(sample_inputs)
    for text, pred, prob_row in zip(sample_inputs, preds, probs):
        confidence = prob_row.max()
        print(f"  '{text}'  -->  {pred} ({confidence:.1%} confidence)")


if __name__ == "__main__":
    main()