import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
from datetime import date

# ---------------------------
# Setup
# ---------------------------
st.set_page_config(page_title="Personal Finance Dashboard", layout="wide")

DATA_FILE = "transactions.csv"

if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Notes"])
    df.to_csv(DATA_FILE, index=False)

# ---------------------------
# Load data
# ---------------------------
def load_data():
    return pd.read_csv(DATA_FILE, parse_dates=["Date"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

df = load_data()

# ---------------------------
# Sidebar – Add Transaction
# ---------------------------
st.sidebar.header("➕ Add Transaction")

with st.sidebar.form("add_form"):
    t_date = st.date_input("Date", value=date.today())
    t_type = st.selectbox("Type", ["Income", "Expense"])
    t_category = st.selectbox(
        "Category",
        ["Salary", "Food", "Shopping", "Bills", "Travel", "Investment", "Health", "Other"]
    )
    t_amount = st.number_input("Amount", min_value=1.0, step=1.0)
    t_notes = st.text_input("Notes (optional)")
    submitted = st.form_submit_button("Add")

if submitted:
    new_row = {
        "Date": pd.to_datetime(t_date),
        "Type": t_type,
        "Category": t_category,
        "Amount": t_amount,
        "Notes": t_notes
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_data(df)
    st.sidebar.success("Transaction added successfully ✔️")

# ---------------------------
# Dashboard Title
# ---------------------------
st.title("💰 Personal Finance Dashboard")
st.write("Track your income, expenses, and savings in one place.")

# ---------------------------
# KPI Cards
# ---------------------------
income = df[df["Type"] == "Income"]["Amount"].sum()
expense = df[df["Type"] == "Expense"]["Amount"].sum()
balance = income - expense

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Total Income", value=f"₹ {income:,.2f}")

with col2:
    st.metric(label="Total Expense", value=f"₹ {expense:,.2f}")

with col3:
    st.metric(label="Current Balance", value=f"₹ {balance:,.2f}")

st.markdown("---")

# ---------------------------
# Transaction Table
# ---------------------------
st.subheader("📋 Transaction History")

st.dataframe(
    df.sort_values(by="Date", ascending=False),
    use_container_width=True
)

# ---------------------------
# Charts Section
# ---------------------------
st.subheader("📊 Analytics & Reports")

chart_col1, chart_col2 = st.columns(2)

# -------- Expense by Category Pie Chart --------
with chart_col1:
    st.write("Expense by Category")
    exp_df = df[df["Type"] == "Expense"]
    if not exp_df.empty:
        cat_data = exp_df.groupby("Category")["Amount"].sum()

        fig1, ax1 = plt.subplots()
        ax1.pie(cat_data, labels=cat_data.index, autopct="%1.1f%%")
        ax1.axis("equal")
        st.pyplot(fig1)
    else:
        st.info("No expense data available")

# -------- Monthly Trend Line Chart --------
with chart_col2:
    st.write("Monthly Income vs Expense")

    if not df.empty:
        monthly = df.copy()
        monthly["Month"] = monthly["Date"].dt.to_period("M").astype(str)
        monthly_summary = monthly.pivot_table(
            index="Month",
            columns="Type",
            values="Amount",
            aggfunc="sum",
            fill_value=0,
        )

        fig2, ax2 = plt.subplots()
        monthly_summary.plot(ax=ax2)
        ax2.set_xlabel("Month")
        ax2.set_ylabel("Amount")
        ax2.set_title("Monthly Trend")
        ax2.grid(True)

        st.pyplot(fig2)
    else:
        st.info("No data available yet")

# ---------------------------
# Download CSV
# ---------------------------
st.markdown("---")
st.subheader("📥 Download Your Data")

st.download_button(
    label="Download transactions as CSV",
    data=df.to_csv(index=False),
    file_name="my_finance_data.csv",
    mime="text/csv"
)
