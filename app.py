import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

INPUT_FILE = "propgururesults_with_distances_v11.csv"
TRAINS = "train_stations.csv"

st.title("KL Rentals Explorer")

df = pd.read_csv(INPUT_FILE)
df = df.dropna(subset=[
    "latitude", "longitude","price_rm", "bedrooms_clean", "area_sqft"])
for col in ["latitude", "longitude", "distance_to_klcc_km", "price_rm", "bedrooms_clean", "area_sqft"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna()

df_trains = pd.read_csv(TRAINS)
df_trains = df_trains.dropna(subset=[
    "latitude", "longitude"])
df_trains["latitude"] = pd.to_numeric(df_trains["latitude"], errors="coerce")
df_trains["longitude"] = pd.to_numeric(df_trains["longitude"], errors="coerce")

st.sidebar.header("Filters")

px.set_mapbox_access_token(st.secrets["MAPBOX_TOKEN"])

# =========================
# USER INPUT (SQFT FILTER)
# =========================

min_sqft = st.sidebar.number_input("Min Sqft", value=0)
max_sqft = st.sidebar.number_input("Max Sqft", value=0)
min_price = st.sidebar.number_input("Min Price (RM)", value=0)
max_price = st.sidebar.number_input("Max Price (RM)", value=0)
min_bedrooms = st.sidebar.number_input("Min Bedrooms", value=0)
max_bedrooms = st.sidebar.number_input("Max Bedrooms", value=0)

# Apply filter only if values > 0
if min_sqft > 0:
    df = df[df["area_sqft"] >= min_sqft]

if max_sqft > 0:
    df = df[df["area_sqft"] <= max_sqft]

if min_price > 0:
    df = df[df["price_rm"] >= min_price]

if max_price > 0:
    df = df[df["price_rm"] <= max_price]

if min_bedrooms > 0:
    df = df[df["bedrooms_clean"] >= min_bedrooms]

if max_bedrooms > 0:
    df = df[df["bedrooms_clean"] <= max_bedrooms]
    
# =========================
# TRAIN LINES
# =========================

train_lines = df_trains["line"].dropna().unique()

selected_lines = st.sidebar.multiselect(
    "Select Train Lines",
    options=train_lines,
    default=train_lines
)

# =========================
# PRICE BUCKETS
# =========================
def price_bucket(price):
    if price < 1000:
        return "RM 0–999"
    elif price < 2000:
        return "RM 1k–2k"
    elif price < 3000:
        return "RM 2k–3k"
    elif price < 5000:
        return "RM 3k–5k"
    else:
        return "RM 5k+"

df["price_bucket"] = df["price_rm"].apply(price_bucket)


# =========================
# bedrooms CATEGORY
# =========================
df["unit_type"] = df["bedrooms_clean"].apply(
    lambda x: "≥3 Bedrooms" if x >= 3 else "<3 Bedrooms"
)

# =========================
# PLOT
# =========================

fig = px.scatter_mapbox(
        df, lat="latitude", lon="longitude",
        hover_name="title",
        hover_data=["property_type", "price_rm", "area_sqft", "bedrooms_clean", "year_built"],
        color="price_bucket",
        zoom=11,
        height=600)

fig.add_trace(
    go.Scattermapbox(
        mode="markers+text",
        lat=[3.1579],
        lon=[101.7123],
        marker=dict(symbol="marker",size=15,color="red"),
        text=["KLCC"],
        textposition="bottom center",
        textfont = dict(size=18, color="black", family="Open Sans Extrabold"),
        hoverinfo="text",
        showlegend=False
        )
)

df_trains_filtered = df_trains[df_trains["line"].isin(selected_lines)]

fig.add_trace(
    go.Scattermapbox(
        mode="markers+text ",
        lat=df_trains_filtered["latitude"],
        lon=df_trains_filtered["longitude"],
        marker=dict(
            symbol="rail-light",
            size=14,
        ),
        text=df_trains_filtered["station_name"],
        textposition="bottom center",
        textfont=dict(size=12, color="white", family="Open Sans Extrabold"),
        hovertemplate="%{text}<br>%{customdata}<extra></extra>",
        customdata=df_trains_filtered["line"],
        name="Train Stations",
        showlegend=False
    )
)

#fig.add_trace(
    #go.Scattermapbox(
    #    mode="markers+text",
     #   lat=df_trains["latitude"],
     #   lon=df_trains["longitude"],
      #  marker=dict(
       #     symbol="rail-light",
        #    size=10,
            #color=df_trains["line"].map({
                #"LRT Kelana Jaya":"red",
                #"LRT Ampang/Sri Petaling":"blue",
                #"MRT Kajang":"green",
                #"MRT Putrajaya":"yellow"})
         #   ),
        #text=df_trains["station_name"],
       # textposition="bottom center",
        #textfont = dict(size=10, color="black", family="Open Sans Extrabold"),
        #hovertext=df_trains["line"],
        #name="Train Stations",
        #showlegend=False
        #)
#)

fig.update_layout(mapbox_style="dark")
st.plotly_chart(fig)

with st.expander("Data View"):
    st.dataframe(df)
