import pandas as pd

#UNDERSTANDING THE SCHEMA
file = "player_data/February_10/f4e072fa-b7af-4761-b567-1d95b7ad0108_b71aaad8-aa62-4b3a-8534-927d4de18f22.nakama-0"
df = pd.read_parquet(file)
print(df.head())

print("Columns:")
print(df.columns)

print("\nData Types:")
print(df.dtypes)

print("\nEvent Types:")
df["event"] = df["event"].str.decode("utf-8")
print(df["event"].unique())
