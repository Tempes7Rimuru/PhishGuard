import pandas as pd
from pathlib import Path
from joblib import dump
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix

from backend.url_analyzer import analyze_url

DATA_PATH = Path("data/PhiUSIIL_Phishing_URL_Dataset.csv")
MODEL_PATH =Path("models/Phishing_model.joblib")

def load_dataset():
    if not DATA_PATH.exists():
        print("Dataset file not found at:", DATA_PATH)
        return None
    
    df = pd.read_csv(DATA_PATH, usecols=["URL", "label"])
    df["label"] = df["label"].map({0:1, 1:0})
    print("Dataset loaded: ", len(df))
    print(df.head())
    return df

def extract_features(urls, labels):
    features = []
    for url, label in zip(urls, labels):
        try:
            feature_vector = analyze_url(url)
            features.append((feature_vector, label))
        except ValueError as e:
            print("Invalid URL skipped:", e)
    return features

def main():
    df = load_dataset()
    if df is None:
        return None
    url = df["URL"]
    label = df["label"]
    records = extract_features(url, label)
    print("Successfully extracted:", len(records))
    X = []
    y = []

    for feature, label in records:
        X.append(feature)
        y.append(label)
    X= pd.DataFrame(X)
    y = pd.Series(y)
    # X = X.drop(columns=["path_length"])
    X_train, X_test, y_train, y_test = model_train(X, y)

def model_train(X, y):
    # print(type(X))
    # print(type(y))
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size= 0.2, random_state= 42, stratify= y)

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter= 1000))              
        ])
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(classification_report(y_test, y_pred))
    print(confusion_matrix(y_test, y_pred))

    MODEL_PATH.parent.mkdir(parents= True, exist_ok= True)
    dump(model, MODEL_PATH)
    print("Model saved at: ", MODEL_PATH)
    
    return X_train, X_test, y_train, y_test




if __name__ == "__main__":
    main()