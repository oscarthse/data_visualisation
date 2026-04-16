import random
import time
import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.title("Chart A/B Test")

# dataset picker
files = ["disasters.csv", "airports.csv"]
source = st.sidebar.selectbox("Dataset", files + ["Upload"])

if source == "Upload":
    up = st.sidebar.file_uploader("CSV", type="csv")
    if up is None:
        st.stop()
    df = pd.read_csv(up)
else:
    df = pd.read_csv(os.path.join(os.path.dirname(__file__), source))

cat_cols = df.select_dtypes(include="object").columns.tolist()
num_cols = df.select_dtypes(include="number").columns.tolist()

category = st.sidebar.selectbox("Group by", cat_cols)
agg = st.sidebar.selectbox("Aggregation", ["count", "sum", "mean"])
numeric = st.sidebar.selectbox("Numeric", num_cols) if agg != "count" else None

# aggregate + top 10
if agg == "count":
    data = df.groupby(category).size().reset_index(name="value")
    value = "value"
else:
    data = df.groupby(category, as_index=False)[numeric].agg(agg)
    value = numeric
data = data.sort_values(value, ascending=False).head(10)

question = "Which " + category + " has the highest " + (agg if agg == "count" else agg + " of " + numeric) + "?"
st.subheader("Question: " + question)

if st.button("Show me a chart"):
    st.session_state["pick"] = random.choice(["A", "B"])
    st.session_state["t0"] = time.time()
    st.session_state["done"] = False

if "pick" in st.session_state:
    fig, ax = plt.subplots()
    if st.session_state["pick"] == "A":
        sns.barplot(data=data, x=category, y=value, ax=ax)
        plt.xticks(rotation=40, ha="right")
    else:
        sns.barplot(data=data, y=category, x=value, ax=ax)
    st.pyplot(fig)

    if not st.session_state.get("done") and st.button("Did I answer your question?"):
        st.session_state["elapsed"] = time.time() - st.session_state["t0"]
        st.session_state["done"] = True
        st.rerun()

    if st.session_state.get("done"):
        st.success("Took " + str(round(st.session_state["elapsed"], 2)) + "s (Chart " + st.session_state["pick"] + ")")
