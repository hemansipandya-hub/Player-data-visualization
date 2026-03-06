import streamlit as st
import plotly.graph_objects as go
from PIL import Image
import numpy as np
import pandas as pd
import os
import time

from data_loader import load_all_player_data
from coordinate_mapper import map_coordinates
from scipy.ndimage import gaussian_filter


# -------------------------------------------------
# PAGE SETUP
# -------------------------------------------------

st.set_page_config(layout="wide")
st.title("🎮 Player Journey Visualization Tool")


# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

@st.cache_data
def load_data():
    df = load_all_player_data()
    df = map_coordinates(df)
    return df


df = load_data()


# -------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------

st.sidebar.header("Filters")

dates = sorted(df["date"].unique())
selected_date = st.sidebar.selectbox("Select Date", dates)

filtered_df = df[df["date"] == selected_date]


maps = filtered_df["map_id"].unique()
selected_map = st.sidebar.selectbox("Select Map", maps)

filtered_df = filtered_df[filtered_df["map_id"] == selected_map]


matches = filtered_df["match_id"].unique()
selected_match = st.sidebar.selectbox("Select Match", matches)

filtered_df = filtered_df[filtered_df["match_id"] == selected_match]


# -------------------------------------------------
# MAIN PLAYER (NOW BELOW MATCH)
# -------------------------------------------------

players = filtered_df["user_id"].unique()

main_player = st.sidebar.selectbox(
    "Select Main Player",
    players
)


# -------------------------------------------------
# REPLAY STATE
# -------------------------------------------------

if "playing" not in st.session_state:
    st.session_state.playing = False

if "replay_index" not in st.session_state:
    st.session_state.replay_index = 0


# -------------------------------------------------
# SORT MATCH DATA
# -------------------------------------------------

filtered_df = filtered_df.sort_values("ts").reset_index(drop=True)

full_df = filtered_df.copy()

max_events = len(full_df) - 1


# -------------------------------------------------
# REPLAY SLIDER
# -------------------------------------------------

selected_index = st.sidebar.slider(
    "Replay Progress",
    min_value=0,
    max_value=max_events,
    value=int(st.session_state.replay_index),
    step=1
)

if not st.session_state.playing:
    st.session_state.replay_index = selected_index


# -------------------------------------------------
# PLAY / PAUSE
# -------------------------------------------------

col1, col2 = st.sidebar.columns(2)

if col1.button("▶ Play"):
    st.session_state.playing = True

if col2.button("⏸ Pause"):
    st.session_state.playing = False

# -------------------------------------------------
# MAP LEGEND
# -------------------------------------------------
st.sidebar.divider()
st.sidebar.markdown("### Map Legend")

st.sidebar.markdown(
    '<span style="color:red;">●</span> Main Player Path',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:yellow;">●</span> Other Players Path',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:#bb66ff;">●</span> Dead Player Path',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:lime;">◆</span> Loot',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:red;">✖</span> Kill',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:orange;">✖</span> Bot Kill',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:cyan;">▼</span> Bot Killed',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:white;">○</span> Player Death',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<span style="color:purple;">▲</span> Storm Death',
    unsafe_allow_html=True
)
# -------------------------------------------------
# HEATMAP MODE
# -------------------------------------------------

heatmap_mode = st.sidebar.radio(
    "Heatmap Mode",
    ["None", "Movement Density", "Combat Hotspots", "Loot Density"]
)


# -------------------------------------------------
# LOAD MINIMAP
# -------------------------------------------------

base_path = f"player_data/minimaps/{selected_map}_Minimap"

if os.path.exists(base_path + ".png"):
    map_path = base_path + ".png"
else:
    map_path = base_path + ".jpg"

map_image = Image.open(map_path)

fig = go.Figure()


# -------------------------------------------------
# AUTO REPLAY
# -------------------------------------------------

if st.session_state.playing:

    st.session_state.replay_index += 1

    if st.session_state.replay_index >= max_events:
        st.session_state.replay_index = max_events
        st.session_state.playing = False

    time.sleep(0.05)
    st.rerun()


# -------------------------------------------------
# DATA UNTIL CURRENT FRAME
# -------------------------------------------------

past_df = full_df.iloc[: st.session_state.replay_index + 1]


# -------------------------------------------------
# MOVEMENT DATA
# -------------------------------------------------

movement_df = past_df[
    past_df["event"].isin(["Position", "BotPosition"])
]


# -------------------------------------------------
# DEATH TIMES
# -------------------------------------------------

death_events = ["Killed", "BotKilled", "KilledByStorm"]

death_times = (
    past_df[full_df["event"].isin(death_events)]
    .groupby("user_id")["ts"]
    .min()
)


# -------------------------------------------------
# PLAYER PATHS
# -------------------------------------------------

current_time = past_df["ts"].max()

for player_id, player_data in movement_df.groupby("user_id"):

    player_data = player_data.sort_values("ts")

    death_time = death_times.get(player_id)
    death_happened = death_time is not None and current_time >= death_time

    is_main = player_id == main_player
    if death_happened:
        path_color = "#bb66ff"   # purple
    else:
        path_color = "red" if is_main else "gold"

    # -------------------------------------------------
    # PLAYER NEVER DIED
    # -------------------------------------------------

    if not death_happened:

        if len(player_data) == 0:
            continue

        # Glow for main player
        if is_main:
            fig.add_trace(
                go.Scatter(
                    x=player_data["map_x"],
                    y=player_data["map_y"],
                    mode="lines",
                    line=dict(width=12, color="rgba(255,0,0,0.25)"),
                    showlegend=False
                )
            )

        fig.add_trace(
            go.Scatter(
                x=player_data["map_x"],
                y=player_data["map_y"],
                mode="lines",
                line=dict(
                    width=5 if is_main else 2,
                    color=path_color,
                    dash=None if is_main else "dot"
                ),
                showlegend=False
            )
        )

    # -------------------------------------------------
    # PLAYER DIED
    # -------------------------------------------------

    else:

        alive_path = player_data[player_data["ts"] <= death_time]

        if len(alive_path) == 0:
            continue

        normal_path = alive_path.iloc[:-1]

        # Draw normal path
        if len(normal_path) > 1:

            if is_main:
                fig.add_trace(
                    go.Scatter(
                        x=normal_path["map_x"],
                        y=normal_path["map_y"],
                        mode="lines",
                        line=dict(width=12, color="rgba(255,0,0,0.25)"),
                        showlegend=False
                    )
                )

            fig.add_trace(
                go.Scatter(
                    x=normal_path["map_x"],
                    y=normal_path["map_y"],
                    mode="lines",
                    line=dict(
                        width=5 if is_main else 2,
                        color=path_color,
                        dash=None if is_main else "dot"
                    ),
                    showlegend=False
                )
            )

        # -------------------------------------------------
        # FINAL MOVEMENT BEFORE DEATH (PURPLE SEGMENT)
        # -------------------------------------------------

        if len(alive_path) >= 2:

            death_segment = alive_path.iloc[-2:]

            fig.add_trace(
                go.Scatter(
                    x=death_segment["map_x"],
                    y=death_segment["map_y"],
                    mode="lines",
                    line=dict(
                        width=5,
                        color="#bb66ff"
                    ),
                    showlegend=False
                )
            )

        # -------------------------------------------------
        # DRAW DEATH LOCATION
        # -------------------------------------------------

        death_point = alive_path.iloc[-1]

        fig.add_trace(
            go.Scatter(
                x=[death_point["map_x"]],
                y=[death_point["map_y"]],
                mode="markers",
                marker=dict(
                    size=12,
                    color="#bb66ff",
                    line=dict(width=2, color="white")
                ),
                showlegend=False
            )
        )
# -------------------------------------------------
# CURRENT PLAYER POSITIONS
# -------------------------------------------------

current_positions = []

for player_id, player_data in movement_df.groupby("user_id"):

    player_data = player_data.sort_values("ts")

    if len(player_data) == 0:
        continue

    death_time = death_times.get(player_id)
    death_happened = death_time is not None and current_time >= death_time
    last = player_data.iloc[-1]

    # Skip drawing position if player already died
    if death_time is not None and last["ts"] >= death_time:
        continue

    current_positions.append(last)


current_positions = pd.DataFrame(current_positions)

if not current_positions.empty:

    colors = current_positions["user_id"].apply(
        lambda x: "red" if x == main_player else "gold"
    )

    fig.add_trace(
        go.Scatter(
            x=current_positions["map_x"],
            y=current_positions["map_y"],
            mode="markers",
            marker=dict(
                size=9,
                color=colors,
                line=dict(
                    width=2,
                    color="white"
                )
            ),
            showlegend=False
        )
    )
# -------------------------------------------------
# EVENT MARKERS
# -------------------------------------------------

event_df = past_df[
    ~past_df["event"].isin(["Position", "BotPosition"])
]


event_styles = {
    "Loot": {"color": "lime", "symbol": "diamond", "size": 8},
    "Kill": {"color": "red", "symbol": "x", "size": 12},
    "BotKill": {"color": "orange", "symbol": "x", "size": 12},
    "Killed": {"color": "white", "symbol": "circle", "size": 16}
}

for event_type, style in event_styles.items():

    subset = event_df[event_df["event"] == event_type]

    if len(subset) > 0:

        fig.add_trace(
            go.Scatter(
                x=subset["map_x"],
                y=subset["map_y"],
                mode="markers",
                marker=dict(
                color=style["color"],
                symbol=style["symbol"],
                size=style["size"],
                line=dict(color="black", width=2)
        ),
                name=event_type,
                showlegend=False
            )
        )


# -------------------------------------------------
# KILL ARROWS
# -------------------------------------------------

kill_df = event_df[event_df["event"] == "Kill"]

for _, kill in kill_df.iterrows():

    attacker = kill["killer_id"]
    victim = kill["user_id"]

    attacker_pos = movement_df[movement_df["user_id"] == attacker].tail(1)
    victim_pos = movement_df[movement_df["user_id"] == victim].tail(1)

    if attacker_pos.empty or victim_pos.empty:
        continue

    ax = attacker_pos.iloc[0]["map_x"]
    ay = attacker_pos.iloc[0]["map_y"]

    vx = victim_pos.iloc[0]["map_x"]
    vy = victim_pos.iloc[0]["map_y"]

    fig.add_trace(
        go.Scatter(
            x=[ax, vx],
            y=[ay, vy],
            mode="lines",
            line=dict(color="red", width=2),
            showlegend=False
        )
    )


# -------------------------------------------------
# SMOOTH GAME-STYLE HEATMAP
# -------------------------------------------------
PLAYER_HEAT = [
    [0, "#0011ff"],
    [0.3, "#00d4ff"],
    [0.6, "#00ff8c"],
    [1, "#ffff00"]
]

KILL_HEAT = [
    [0, "#2b0000"],
    [0.3, "#8b0000"],
    [0.6, "#ff4500"],
    [1, "#ffff00"]
]

LOOT_HEAT = [
    [0, "#002b00"],
    [0.3, "#006400"],
    [0.6, "#00ff00"],
    [1, "#adff2f"]
]

if heatmap_mode != "None":

    if heatmap_mode == "Movement Density":
        heat_df = movement_df
        colorscale = PLAYER_HEAT

    elif heatmap_mode == "Combat Hotspots":
        heat_df = full_df[full_df["event"].isin(["Kill", "BotKill"])]
        colorscale = KILL_HEAT

    elif heatmap_mode == "Loot Density":
        heat_df = full_df[full_df["event"] == "Loot"]
        colorscale = LOOT_HEAT

    else:
        heat_df = None


    if heat_df is not None and len(heat_df) > 0:

        # Create 2D histogram
        heatmap, xedges, yedges = np.histogram2d(
            heat_df["map_x"],
            heat_df["map_y"],
            bins=150,
            range=[[0, 1024], [0, 1024]]
        )

        # Smooth heatmap
        heatmap = gaussian_filter(heatmap, sigma=8)

        # Plot heatmap
        fig.add_trace(
            go.Heatmap(
                z=heatmap.T,
                x=np.linspace(0, 1024, heatmap.shape[0]),
                y=np.linspace(0, 1024, heatmap.shape[1]),
                colorscale=colorscale,
                opacity=0.35,
                showscale=True,
                colorbar=dict(
                    title="Density",
                    x=1.15
                )
            )
        )

# -------------------------------------------------
# DRAW DEATH MARKERS
# -------------------------------------------------

death_df = past_df[past_df["event"].isin(["Killed", "BotKilled", "KilledByStorm"])]

for _, row in death_df.iterrows():

    event = row["event"]

    if event == "Killed":
        color = "white"
        symbol = "circle"
        size = 18

    elif event == "BotKilled":
        color = "cyan"
        symbol = "triangle-down"
        size = 14

    elif event == "KilledByStorm":
        color = "#bb66ff"
        symbol = "triangle-up"
        size = 28

    fig.add_trace(
        go.Scatter(
            x=[row["map_x"]],
            y=[row["map_y"]],
            mode="markers",
            marker=dict(
                size=size,
                color=color,
                symbol=symbol,
                line=dict(width=3, color="black")
            ),
            showlegend=False
        )
    )
# -------------------------------------------------
# MINIMAP
# -------------------------------------------------

fig.update_layout(
    images=[
        dict(
            source=map_image,
            xref="x",
            yref="y",
            x=0,
            y=0,
            sizex=1024,
            sizey=1024,
            layer="below"
        )
    ]
)

fig.update_xaxes(range=[0, 1024], visible=False)

fig.update_yaxes(
    range=[1024, 0],
    scaleanchor="x",
    scaleratio=1,
    visible=False
)

fig.update_layout(
    width=950,
    height=850,
    title=f"Map: {selected_map} | Match: {selected_match}",
    showlegend=False   # 🔴 important
)


st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------
# KILL TIMELINE
# -------------------------------------------------

st.subheader("⚔ Kill Timeline")

kill_events = past_df[past_df["event"].isin(["Kill", "BotKill"])]

timeline_rows = []

for _, row in kill_events.iterrows():

    killer = row.get("killer_id")

    if pd.isna(killer):
        if row["event"] == "BotKill":
            killer = "Bot"
        else:
            killer = "Environment"

    victim = row.get("user_id", "Unknown")

    event_type = row["event"]

    if event_type == "Kill":
        label = "Player Kill"
    else:
        label = "Bot Kill"

    timeline_rows.append({
        "Time": row["ts"],
        "Killer": killer,
        "Victim": victim,
        "Type": label
    })

timeline_df = pd.DataFrame(timeline_rows)

if len(timeline_df) > 0:
    st.dataframe(
        timeline_df.sort_values("Time"),
        use_container_width=True
    )
else:
    st.info("No kills yet in the current replay frame.")

# -------------------------------------------------
# PLAYER SURVIVAL DURATION
# -------------------------------------------------

st.subheader("⏱ Player Survival Duration")

# First appearance of each player
spawn_times = (
    full_df
    .groupby("user_id")["ts"]
    .min()
)

# Death events
death_events = ["Killed", "BotKilled", "KilledByStorm"]

death_times = (
    full_df[full_df["event"].isin(death_events)]
    .groupby("user_id")["ts"]
    .min()
)

survival_rows = []

for player in spawn_times.index:

    start = spawn_times[player]

    if player in death_times:
        end = death_times[player]
    else:
        end = full_df["ts"].max()   # survived till end

    duration = (end - start).total_seconds()

    survival_rows.append({
        "Player": player,
        "Survival Seconds": duration
    })

survival_df = pd.DataFrame(survival_rows)

survival_df = survival_df.sort_values("Survival Seconds", ascending=False)

fig_survival = go.Figure()

fig_survival.add_trace(
    go.Bar(
        x=survival_df["Player"].astype(str),
        y=survival_df["Survival Seconds"],
        marker_color="#4cc9f0"
    )
)

fig_survival.update_layout(
    xaxis_title="Player",
    yaxis_title="Survival Time (seconds)",
    height=400
)

st.plotly_chart(fig_survival, use_container_width=True)


# -------------------------------------------------
# DATASET OVERVIEW
# -------------------------------------------------

st.subheader("Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Events Displayed", len(past_df))
col2.metric("Players", past_df["user_id"].nunique())
col3.metric("Event Types", past_df["event"].nunique())


# -------------------------------------------------
# EVENT COUNTS
# -------------------------------------------------

st.subheader("Event Types")

event_counts = (
    past_df["event"]
    .value_counts()
    .reset_index()
)

event_counts.columns = ["Event Type", "Count"]

st.dataframe(event_counts, use_container_width=True)
