
import pandas as pd
from pathlib import Path

files = list(Path("data").glob("*.csv"))

if not files:
    print("No CSV found inside the data folder.")
else:
    filepath = files[0]
    df = pd.read_csv(filepath, nrows=5)

    print("File:", filepath)
    print("Columns:", df.columns.tolist())
    print("Sample:")
    print(df.head())

    # Read label counts from the full dataset
    labels = pd.read_csv(filepath, usecols=["label"])
    print("\nLabel counts:")
    print(labels["label"].value_counts())
