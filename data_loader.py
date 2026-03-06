# Load all the data from the player_data folder

import pandas as pd
import os


def load_all_player_data(base_folder="player_data"):

    all_dfs = []

    for root, dirs, files in os.walk(base_folder):

        for file in files:

            if file.endswith(".nakama-0"):

                file_path = os.path.join(root, file)

                try:
                    df = pd.read_parquet(file_path)

                    # decode event column
                    df["event"] = df["event"].str.decode("utf-8")

                    # detect bots
                    df["is_bot"] = df["user_id"].astype(str).str.isnumeric()

                    # extract date from folder name
                    date = os.path.basename(root)

                    # skip minimap folder if encountered
                    if date.lower() == "minimaps":
                        continue

                    df["date"] = date

                    all_dfs.append(df)

                except Exception as e:
                    print("Error reading:", file_path, e)

    if len(all_dfs) == 0:
        raise ValueError("No parquet files found in player_data folder")

    combined_df = pd.concat(all_dfs, ignore_index=True)

    return combined_df