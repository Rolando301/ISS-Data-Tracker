import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import time

# ---- CONFIG ----
N_SAMPLES = 50
SLEEP_SECONDS = 1
url = "https://api.wheretheiss.at/v1/satellites/25544"

# ---- DATA COLLECTION ----
data_list = []

print("Collecting ISS data...")

for i in range(N_SAMPLES):
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        data_list.append({
            "timestamp": data["timestamp"],
            "latitude": data["latitude"],
            "longitude": data["longitude"],
            "altitude": data["altitude"],
            "velocity": data["velocity"],
            "visibility": data["visibility"],
            "solar_lat": data["solar_lat"],
            "solar_lon": data["solar_lon"],
            "footprint": data["footprint"]
        })

        print(
            f"[{i+1}/{N_SAMPLES}] "
            f"Lat: {data['latitude']:.2f}, Lon: {data['longitude']:.2f}, "
            f"Alt: {data['altitude']:.2f} km, Vis: {data['visibility']}"
        )
    else:
        print("Error:", response.status_code)

    time.sleep(SLEEP_SECONDS)

# Convert collected data to DataFrame
df = pd.DataFrame(data_list)

# Convert timestamps to datetime
df["datetime"] = pd.to_datetime(df["timestamp"], unit='s')

# ---- AVERAGE STATS BAR CHART ----

avg_stats = {
    "Avg Altitude (km)": df["altitude"].mean(),
    "Avg Velocity (km/h)": df["velocity"].mean(),
    "Avg Footprint (km)": df["footprint"].mean(),
    "Avg Solar Lat (°)": df["solar_lat"].mean(),
    "Avg Solar Lon (°)": df["solar_lon"].mean()
}

avg_stats_df = pd.DataFrame({
    "Metric": list(avg_stats.keys()),
    "Value": list(avg_stats.values())
})

fig_bar = px.bar(
    avg_stats_df,
    x="Metric",
    y="Value",
    color="Metric",
    text="Value",
    title="ISS Average Stats",
    template="plotly_white"
)

fig_bar.update_traces(texttemplate='%{text:.2f}', textposition='outside')
fig_bar.update_layout(uniformtext_minsize=8, uniformtext_mode='hide')

fig_bar.show()
fig_bar.write_html("avg_stats_bar.html")

# ---- VISIBILITY COUNTS BAR CHART ----

vis_counts = Counter(df["visibility"])
vis_df = pd.DataFrame({
    "Visibility": list(vis_counts.keys()),
    "Count": list(vis_counts.values())
})

fig_vis = px.bar(
    vis_df,
    x="Visibility",
    y="Count",
    color="Visibility",
    title="ISS Visibility Over Time",
    text="Count",
    template="plotly_white"
)
fig_vis.update_traces(textposition='outside')

fig_vis.show()
fig_vis.write_html("visibility_bar.html")

# ---- SOLAR POSITION SCATTER ----

fig_solar = px.scatter(
    df,
    x="solar_lon",
    y="solar_lat",
    title="Solar Position Relative to ISS Observation",
    labels={"solar_lon":"Solar Longitude (°)", "solar_lat":"Solar Latitude (°)"},
    template="plotly_white"
)

fig_solar.show()
fig_solar.write_html("solar_scatter.html")

# ---- ALTITUDE & VELOCITY TIME SERIES ----

fig_time = go.Figure()

fig_time.add_trace(go.Scatter(
    x=df["datetime"],
    y=df["altitude"],
    mode="lines+markers",
    name="Altitude (km)",
    line=dict(color="skyblue")
))

fig_time.add_trace(go.Scatter(
    x=df["datetime"],
    y=df["velocity"],
    mode="lines+markers",
    name="Velocity (km/h)",
    line=dict(color="salmon")
))

fig_time.update_layout(
    title="ISS Altitude and Velocity Over Time",
    xaxis_title="Time (UTC)",
    yaxis_title="Value",
    template="plotly_white"
)

fig_time.show()
fig_time.write_html("altitude_velocity_timeseries.html")

# ---- MAP VISUALIZATION OF ISS TRACK ----

fig_map = px.scatter_geo(
    df,
    lat="latitude",
    lon="longitude",
    title="ISS Track Around the Globe",
    projection="natural earth",
    template="plotly_white"
)

fig_map.update_traces(marker=dict(color='red', size=6))
fig_map.show()
fig_map.write_html("iss_track_map.html")

print("All upgraded plots generated and saved!")
