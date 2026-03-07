# Player Journey Visualization Tool

## Overview

The **Player Journey Visualization Tool** is an interactive application designed to visualize player movements and key events during a game match. It enables users—such as **level designers, analysts, and game developers**—to replay match telemetry and understand player behavior on the map.

The tool reads **player telemetry data stored in parquet files**, processes it, and renders an **interactive map visualization** where player paths, events, and movement density can be explored over time.

---

## Key Features

### 1. Match Playback

* Timeline-based playback to observe how the match unfolds.
* Ability to **play, pause, and inspect player movements at different timestamps**.

### 2. Player Movement Paths

* Displays the **trajectory of each player throughout the match**.
* Highlights a **selected player’s path** for easier analysis.

### 3. Event Markers

* Important gameplay events are visualized on the map:

  * Player deaths
  * Storm deaths
* Different markers help distinguish event types.

### 4. Heatmap Visualization

* Generates **heatmaps of player density** to identify areas where players tend to gather or engage.

### 5. Interactive Exploration

Users can:

* Filter or focus on specific players
* Toggle heatmap visibility
* Replay the match timeline

---

## System Architecture (High Level)

The system follows a simple data pipeline:

```
Parquet Telemetry Data
        ↓
Data Loader (Pandas)
        ↓
Coordinate Mapping
        ↓
Data Processing
(Path generation, event detection, heatmaps)
        ↓
Visualization Layer (Plotly)
        ↓
Interactive UI (Streamlit)
```

---

## Tech Stack

* **Python** – Core programming language
* **Pandas** – Data loading and transformation
* **NumPy / SciPy** – Numerical operations and heatmap smoothing
* **Plotly** – Interactive visualizations
* **Streamlit** – Web-based interactive UI
* **Parquet** – Efficient storage format for telemetry data

---

## Project Structure

```
project/
│
├── app.py                     # Main Streamlit application
├── data_loader.py             # Loads parquet telemetry data
├── coordinate_mapper.py       # Converts game coordinates to map coordinates
├── requirements.txt           # Python dependencies
│
├── data/                      # Telemetry parquet files
├── maps/                      # Game map images
└── README.md                  # Project documentation
```

---

## Setup Instructions

### 1. Clone the Repository

```
git clone <repository-url>
cd project
```

### 2. Install Dependencies

```
pip install -r requirements.txt
```

### 3. Run the Application

```
streamlit run app.py
```

The application will open in your browser.

---

## Data Requirements

The tool expects **parquet files containing player telemetry**, including:

* `user_id` – unique player identifier
* `ts` – timestamp of the event
* `x`, `y` – player coordinates
* event metadata (e.g., death events)

---

## Assumptions

* Telemetry data is **complete and timestamped correctly**.
* Player coordinates follow a **consistent coordinate system**.
* Each dataset represents **a single match**.
* The number of players is small enough for real-time visualization.

---

## Future Improvements

* Frame-based animation for smoother match playback.
* Backend API for scalable data access.
* Support for multi-match analysis.
* WebGL-based rendering for better performance with larger datasets.

---

## Use Cases

This tool can help:

* **Level Designers** analyze player movement patterns.
* **Game Analysts** study match dynamics.
* **Developers** debug gameplay events and telemetry.

