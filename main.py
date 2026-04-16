import random
import time
import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="Chart A/B Test")

presets = {
    "Natural disasters (disasters.csv)": {
        "file": "disasters.csv",
        "cat": "Entity",
        "num": "Deaths",
        "agg": "sum",
        "q": "Which type of natural disaster has caused the most deaths overall?",
    },
    "US airports (airports.csv)": {
        "file": "airports.csv",
        "cat": "state",
        "num": None,
        "agg": "count",
        "q": "Which state has the most airports?",
    },
}


def make_chart_a(data, cat, val, label):
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=data, x=cat, y=val, ax=ax, color="#4C78A8")
    ax.set_title("Chart A — " + label + " (vertical bars)")
    plt.xticks(rotation=35, ha="right")
    fig.tight_layout()
    return fig


def make_chart_b(data, cat, val, label):
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=data, y=cat, x=val, ax=ax, color="#E45756", orient="h")
    ax.set_title("Chart B — " + label + " (horizontal bars, sorted)")
    fig.tight_layout()
    return fig


st.title("Chart A/B Testing Experiment")

st.sidebar.header("Dataset & Variables")
source = st.sidebar.radio("Dataset source", list(presets.keys()) + ["Upload my own CSV"])

df = None
preset = None

if source == "Upload my own CSV":
    up = st.sidebar.file_uploader("Upload a CSV", type=["csv"])
    if up is None:
        st.info("upload a csv in the sidebar to get started")
        st.stop()
    df = pd.read_csv(up)
    st.sidebar.caption("using: " + up.name)
else:
    preset = presets[source]
    path = os.path.join(os.path.dirname(__file__), preset["file"])
    df = pd.read_csv(path)
    st.sidebar.caption("using: " + preset["file"])

cat_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
num_cols = df.select_dtypes(include="number").columns.tolist()

if len(cat_cols) == 0:
    st.error("need at least one categorical column to group by")
    st.stop()

default_cat = preset["cat"] if (preset and preset["cat"] in cat_cols) else cat_cols[0]
category = st.sidebar.selectbox("Group by", cat_cols, index=cat_cols.index(default_cat))

default_agg = preset["agg"] if preset else "count"
aggregation = st.sidebar.selectbox("Aggregation", ["count", "sum", "mean"], index=["count", "sum", "mean"].index(default_agg))

numeric = None
if aggregation != "count":
    if len(num_cols) == 0:
        st.error("no numeric column in this dataset, switch to count")
        st.stop()
    default_num = preset["num"] if (preset and preset["num"] in num_cols) else num_cols[0]
    numeric = st.sidebar.selectbox("Numeric variable", num_cols, index=num_cols.index(default_num))

top_n = st.sidebar.slider("Top N", 5, 25, 10)

if preset:
    question = preset["q"]
elif aggregation == "count":
    question = "Which " + category + " shows up the most?"
else:
    question = "Which " + category + " has the highest " + aggregation + " of " + str(numeric) + "?"

st.subheader("Question:")
st.info(question)

with st.expander("look at the data"):
    st.dataframe(df.head(20), width="stretch")

if aggregation == "count":
    agg_df = df.groupby(category).size().reset_index(name="count")
    value_col = "count"
else:
    agg_df = df.groupby(category, as_index=False)[numeric].agg(aggregation)
    value_col = numeric

agg_df = agg_df.sort_values(value_col, ascending=False).head(top_n)
chart_label = "Top " + str(top_n) + " " + category + " by " + aggregation
if numeric:
    chart_label += " of " + numeric

st.markdown("---")

c1, c2 = st.columns(2)
with c1:
    if st.button("Show me a chart", type="primary", width="stretch"):
        st.session_state["choice"] = random.choice(["A", "B"])
        st.session_state["t0"] = time.time()
        st.session_state["done"] = False
        if "elapsed" in st.session_state:
            del st.session_state["elapsed"]
with c2:
    if st.button("Reset", width="stretch"):
        for k in ["choice", "t0", "done", "elapsed"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

if "choice" in st.session_state:
    pick = st.session_state["choice"]
    if pick == "A":
        st.pyplot(make_chart_a(agg_df, category, value_col, chart_label))
    else:
        st.pyplot(make_chart_b(agg_df, category, value_col, chart_label))

    if not st.session_state.get("done", False):
        if st.button("Did I answer your question?", width="stretch"):
            st.session_state["elapsed"] = time.time() - st.session_state["t0"]
            st.session_state["done"] = True
            st.rerun()

    if st.session_state.get("done"):
        t = st.session_state["elapsed"]
        st.success("took you " + str(round(t, 2)) + " seconds with Chart " + pick)
