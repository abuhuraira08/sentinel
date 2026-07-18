import streamlit as st
import sys
import os
import json
import traceback
import pandas as pd


st.set_page_config(
    page_title="Sentinel Diagnostic",
    layout="wide"
)


st.title("🧪 Sentinel Streamlit Diagnostic")


# -------------------------
# BASIC TEST
# -------------------------

st.success("Streamlit engine loaded")


st.write("Python version:")
st.code(sys.version)


st.write("Current directory:")
st.code(os.getcwd())



# -------------------------
# FILE TEST
# -------------------------

st.header("1. File System Test")


report_path="reports/latest_report.json"


if os.path.exists(report_path):

    st.success(
        "Report file exists"
    )

else:

    st.error(
        "Report file missing"
    )



# -------------------------
# JSON TEST
# -------------------------

st.header("2. JSON Loading Test")


try:

    with open(report_path,"r") as f:

        data=json.load(f)


    st.success(
        "JSON loaded successfully"
    )

    st.json(data)


except Exception as e:

    st.error(
        "JSON failed"
    )

    st.code(
        traceback.format_exc()
    )



# -------------------------
# PANDAS TEST
# -------------------------

st.header("3. Pandas Test")


try:

    alerts=data.get(
        "alerts",
        []
    )


    df=pd.DataFrame(alerts)


    st.success(
        "DataFrame created"
    )

    st.dataframe(df)


except Exception:

    st.error(
        "Pandas failed"
    )

    st.code(
        traceback.format_exc()
    )



# -------------------------
# LOOP TEST
# -------------------------

st.header("4. Runtime Test")


try:

    for i in range(5):

        st.write(
            "Test line",
            i
        )


    st.success(
        "Runtime OK"
    )


except Exception:

    st.code(
        traceback.format_exc()
    )



st.divider()

st.success(
    "Diagnostic completed without crash"
)