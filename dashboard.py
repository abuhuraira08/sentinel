import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px


# PAGE CONFIG
st.set_page_config(
    page_title="Sentinel SOC Dashboard",
    layout="wide"
)


st.title("🛡️ Sentinel SOC Dashboard")
st.subheader("AI Assisted Security Operations Center")


REPORT_FILE = os.path.join(
    "reports",
    "latest_report.json"
)


# ---------------------------
# LOAD JSON REPORT
# ---------------------------

def load_report():

    try:

        if not os.path.exists(REPORT_FILE):
            return None

        with open(REPORT_FILE,"r") as f:
            data=json.load(f)

        return data


    except Exception as e:

        st.error(
            f"JSON Error: {e}"
        )

        return None



report = load_report()



if report is None:

    st.error(
        "Report not found"
    )

    st.write(
        "Expected location:"
    )

    st.code(
        REPORT_FILE
    )

    st.stop()



st.success(
    "Report loaded successfully"
)



# ---------------------------
# DATA
# ---------------------------


alerts = report.get(
    "alerts",
    []
)



if len(alerts)==0:

    st.warning(
        "No alerts found"
    )

    st.stop()



df=pd.DataFrame(alerts)



# ---------------------------
# METRICS
# ---------------------------


a,b,c=st.columns(3)



a.metric(
    "Total Alerts",
    len(df)
)


b.metric(
    "Critical",
    len(
        df[
            df["priority"]=="CRITICAL"
        ]
    )
)


c.metric(
    "Servers",
    df["hostname"].nunique()
)



st.divider()



# ---------------------------
# TABLE
# ---------------------------


st.header(
    "🚨 Active Incidents"
)


st.dataframe(
    df,
    use_container_width=True
)



st.divider()



# ---------------------------
# GRAPH
# ---------------------------


st.header(
    "📊 Severity Distribution"
)


fig=px.pie(
    df,
    names="priority",
    title="Alert Severity"
)


st.plotly_chart(
    fig,
    use_container_width=True
)



st.divider()



# ---------------------------
# SERVER DETAILS
# ---------------------------


st.header(
    "🔍 Server Investigation"
)



choice=st.selectbox(
    "Select Server",
    df["hostname"]
)



server=df[
    df["hostname"]==choice
].iloc[0]



st.json(
    server.to_dict()
)



st.success(
    "Sentinel SOC Dashboard Running"
)