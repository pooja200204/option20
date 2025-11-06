import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

# -------------------------
# Streamlit Page Setup
# -------------------------
st.set_page_config(page_title="Algo Manipulation Simulation", layout="centered")

st.title("🤖 Algo vs Human in a Non-Liquid Option Market")
st.write("""
This interactive simulation shows how an **algo manipulates a non-liquid option**,  
causing a **human buyer** to buy above fair value and take a loss.
""")

# -------------------------
# User Controls
# -------------------------
col1, col2, col3 = st.columns(3)

fair_price = col1.slider("Fair Price (₹)", 20, 100, 40)
bid_start = col2.slider("Initial Bid (₹)", 10, 50, 20)
ask_start = col3.slider("Initial Ask (₹)", 60, 150, 80)

algo_speed = st.slider("Algo Bid Increment Speed", 1, 5, 2)
ask_reset = st.slider("Reset Ask After Manipulation (₹)", 80, 200, 100)

st.divider()

# -------------------------
# Simulation Logic
# -------------------------
algo_bid = bid_start
algo_ask = ask_start

time_steps, bids, asks, events = [], [], [], []

t = 0
time_steps.append(t)
bids.append(algo_bid)
asks.append(algo_ask)

# Step 1: Human buys first
t += 1
human_entry_price = algo_bid + 1
algo_bid += algo_speed

time_steps.append(t)
bids.append(algo_bid)
asks.append(algo_ask)

events.append({
    'Time': t,
    'Event': 'Human Buy',
    'Price': human_entry_price
})

# Step 2: Algo keeps lifting price > fair value
while algo_bid < fair_price * 1.2:
    t += 1
    algo_bid += algo_speed
    algo_ask = algo_bid + 5

    time_steps.append(t)
    bids.append(algo_bid)
    asks.append(algo_ask)

# Step 3: Algo sells to human at inflated price
t += 1
sell_price = round(fair_price * 1.2, 2)

time_steps.append(t)
bids.append(algo_bid)
asks.append(sell_price)

events.append({
    'Time': t,
    'Event': 'Algo Sell to Human',
    'Price': sell_price
})

# Step 4: Algo resets back to non-liquid
for _ in range(3):
    t += 1
    algo_bid = bid_start
    algo_ask = ask_reset

    time_steps.append(t)
    bids.append(algo_bid)
    asks.append(algo_ask)

# -------------------------
# DataFrame
# -------------------------
df = pd.DataFrame({
    'Time': time_steps,
    'Bid': bids,
    'Ask': asks
})
df["Mid"] = (df["Bid"] + df["Ask"]) / 2

events_df = pd.DataFrame(events)

# -------------------------
# ALTair Chart (No errors)
# -------------------------
line_bid = alt.Chart(df).mark_line(color="blue").encode(
    x="Time:Q", y="Bid:Q", tooltip=["Time", "Bid"]
)

line_ask = alt.Chart(df).mark_line(color="red").encode(
    x="Time:Q", y="Ask:Q", tooltip=["Time", "Ask"]
)

line_mid = alt.Chart(df).mark_line(color="gray").encode(
    x="Time:Q", y="Mid:Q"
)

fair_line = alt.Chart(pd.DataFrame({'y': [fair_price]})).mark_rule(
    strokeDash=[4,4], color="black"
).encode(y="y:Q")

points = alt.Chart(events_df).mark_point(size=150).encode(
    x="Time:Q", y="Price:Q", color="Event:N",
    tooltip=["Event", "Price"]
)

labels = alt.Chart(events_df).mark_text(
    dy=-10, fontSize=12
).encode(x="Time:Q", y="Price:Q", text="Event:N")

chart = (line_bid + line_ask + line_mid + fair_line + points + labels).properties(
    width=800, height=400,
    title="Algo Manipulation vs Human Buyer"
)

st.altair_chart(chart, use_container_width=True)

# -------------------------
# P&L Calculation
# -------------------------
final_price = df["Mid"].iloc[-1]
pnl = final_price - sell_price

st.subheader("💰 Human Buyer Loss Summary")
st.write(f"**Bought at (Algo Manipulated Top):** ₹{sell_price}")
st.write(f"**Final Market Mid Price:** ₹{final_price:.2f}")
st.write(f"✅ Human P&L: **₹{pnl:.2f}** per option (Loss)")

# -------------------------
# Event Log
# -------------------------
st.subheader("📄 Event Log")
st.dataframe(events_df)
