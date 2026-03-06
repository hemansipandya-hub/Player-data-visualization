def map_coordinates(df):

    map_configs = {
        "AmbroseValley": {
            "scale": 900,
            "origin_x": -370,
            "origin_z": -473
        },
        "GrandRift": {
            "scale": 581,
            "origin_x": -290,
            "origin_z": -290
        },
        "Lockdown": {
            "scale": 1000,
            "origin_x": -500,
            "origin_z": -500
        }
    }

    pixel_size = 1024

    def convert(row):

        config = map_configs.get(row["map_id"])

        if config is None:
            return (None, None)

        scale = config["scale"]
        origin_x = config["origin_x"]
        origin_z = config["origin_z"]

        # World → UV
        u = (row["x"] - origin_x) / scale
        v = (row["z"] - origin_z) / scale

        # UV → pixel
        pixel_x = u * pixel_size
        pixel_y = (1 - v) * pixel_size

        return pixel_x, pixel_y


    df[["map_x", "map_y"]] = df.apply(
        lambda r: convert(r),
        axis=1,
        result_type="expand"
    )

    
    df["map_x"] = df["map_x"].clip(0, 1024)
    df["map_y"] = df["map_y"].clip(0, 1024)

    return df