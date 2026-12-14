from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import classification_report, confusion_matrix
import tldextract


import pandas as pd
from pathlib import Path
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix
import tldextract

from backend.url_analyzer import analyze_url

DATA_PATH = Path("data/PhiUSIIL_Phishing_URL_Dataset.csv")


def main():
    df = pd.read_csv(DATA_PATH, usecols=["URL", "label"])
    df["label"] = df["label"].map({0: 1, 1: 0})

    # We'll build features and groups from the same valid URL rows.
    extractor = tldextract.TLDExtract(include_psl_private_domains=True)

    features = []
    labels = []
    groups = []

    for url, label in zip(df["URL"], df["label"]):
        try:
            features.append(analyze_url(url))
            labels.append(label)

            hostname = url.split("://", 1)[-1].split("/", 1)[0].split(":", 1)[0]
            extracted = extractor(hostname)
            groups.append(extracted.top_domain_under_public_suffix or hostname)

        except ValueError:
            continue

    X = pd.DataFrame(features)
    y = pd.Series(labels)
    groups = pd.Series(groups)

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.2,
        random_state=42
    )

    train_idx, test_idx = next(splitter.split(X, y, groups))

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=1000))
    ])

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    print("Training URLs:", len(X_train))
    print("Testing URLs:", len(X_test))
    print("Shared domains:", len(
        set(groups.iloc[train_idx]) & set(groups.iloc[test_idx])
    ))

    print("\nClassification Report:")
    print(classification_report(y_test, predictions))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions))


if __name__ == "__main__":
    main()