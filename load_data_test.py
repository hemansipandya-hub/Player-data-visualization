#Test the data loader
from data_loader import load_all_player_data

df = load_all_player_data()

print("Total rows:", len(df))

print("\nColumns:")
print(df.columns)

print("\nMaps:")
print(df["map_id"].unique())

print("\nEvent Types:")
print(df["event"].unique())

print("\nSample Data:")
print(df.head())