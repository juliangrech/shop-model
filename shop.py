import pandas as pd
from sklearn.linear_model import LogisticRegression

DATA_PATH = "data/prices.csv"
VAT_RATE = 0.18


def load_data(path):
    return pd.read_csv(path)


def add_vat(df, rate):
    out = df.copy()
    out["price"] = out["price"] * (1 + rate)
    return out


def train_model(df, seed):
    model = LogisticRegression(random_state=seed)
    model.fit(df[["price"]], df["sold"])
    return model


def main():
    df1 = load_data(DATA_PATH)
    print("Original data frame")
    print(df1.head())
    print("\n\n")

    df2 = add_vat(df1, VAT_RATE)
    print("Data frame with VAT added")
    print(df2.head())
    print("\n\n")

    model = train_model(df2, seed=42)
    print("Model trained")


if __name__ == "__main__":
    main()
