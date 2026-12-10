"""Step 6: Streamlit dashboard.  Run:  streamlit run dashboard/app.py"""
import sys
from pathlib import Path
from urllib.parse import quote_plus

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.express as px
import streamlit as st
from common.config import load_config, ROOT

st.set_page_config(page_title="Network Traffic Analytics", layout="wide")
cfg = load_config()
TABLES = ["label_summary", "protocol_summary", "daily_summary", "daily_label_summary", "top_ports"]


@st.cache_data(show_spinner=False)
def load_from_rds():
    from sqlalchemy import create_engine
    r = cfg["rds"]
    url = f"mysql+pymysql://{r['user']}:{quote_plus(r['password'])}@{r['host']}:{r['port']}/{r['database']}"
    eng = create_engine(url)
    return {t: pd.read_sql(f"SELECT * FROM {t}", eng) for t in TABLES}


@st.cache_data(show_spinner=False)
def load_from_csv():
    d = ROOT / cfg["paths"]["local_processed"] / "aggregates"
    return {t: pd.read_csv(d / f"{t}.csv") for t in TABLES}


st.title("Network Traffic Big Data Analytics")
st.caption("CIC-IDS2017  |  Hadoop HDFS -> PySpark -> AWS S3 -> AWS RDS MySQL")

source = st.sidebar.radio("Data source", ["AWS RDS MySQL", "Local CSV (aggregates)"])
try:
    data = load_from_rds() if source.startswith("AWS") else load_from_csv()
except Exception as e:
    st.error(f"Could not load data from {source}: {e}")
    st.stop()

labels, protos = data["label_summary"], data["protocol_summary"]
daily, daily_label, ports = data["daily_summary"], data["daily_label_summary"], data["top_ports"]

total = int(labels["flows"].sum())
attack = int(labels.loc[labels.traffic_type == "Attack", "flows"].sum())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total flows", f"{total:,}")
c2.metric("Normal flows", f"{total - attack:,}")
c3.metric("Attack flows", f"{attack:,}")
c4.metric("Attack share", f"{100 * attack / total:.2f}%")

left, right = st.columns(2)
with left:
    st.subheader("Normal vs attack traffic")
    tt = labels.groupby("traffic_type", as_index=False)["flows"].sum()
    st.plotly_chart(px.pie(tt, names="traffic_type", values="flows", hole=0.4), use_container_width=True)
with right:
    st.subheader("Attack categories")
    a = labels[labels.traffic_type == "Attack"].sort_values("flows")
    st.plotly_chart(px.bar(a, x="flows", y="label", orientation="h", log_x=True), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Protocol distribution")
    st.plotly_chart(px.bar(protos, x="protocol_name", y="flows", color="traffic_type", barmode="group", log_y=True),
                    use_container_width=True)
with right:
    st.subheader("Daily traffic trend")
    d = daily.sort_values("day_order")
    st.plotly_chart(px.bar(d, x="day", y="flows", color="traffic_type", barmode="stack"), use_container_width=True)

st.subheader("Attack types by day")
dl = daily_label[daily_label.label != "BENIGN"].sort_values("day_order")
st.plotly_chart(px.bar(dl, x="day", y="flows", color="label"), use_container_width=True)

st.subheader("Top targeted destination ports")
tp = ports[ports.traffic_type == "Attack"].head(15)
st.plotly_chart(px.bar(tp, x=tp.destination_port.astype(str), y="flows"), use_container_width=True)

with st.expander("Raw summary tables"):
    st.dataframe(labels, use_container_width=True)
