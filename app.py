import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

FILE_NAME = "expenses.csv"


# ---------- DATA FUNCTIONS ----------

def initialize_file():
    if not os.path.exists(FILE_NAME):
        df = pd.DataFrame(columns=["ID", "Amount", "Category", "Description"])
        df.to_csv(FILE_NAME, index=False)


def load_data():
    return pd.read_csv(FILE_NAME)


def save_data(df):
    df.to_csv(FILE_NAME, index=False)


# ---------- APP START ----------

st.set_page_config(page_title="TrackIt", layout="centered")
st.title("💰 TrackIt")

# --- Custom styling ---
st.markdown(
    """
    <style>
    /* Sidebar spacing */
    [data-testid="stSidebar"] > div:first-child {python -m streamlit run app.py

        padding: 18px 16px;
    }

    /* Radio options: padding, margin and hover background */
    [data-testid="stSidebar"] [role="radiogroup"] > label {
        display: block;
        padding: 8px 12px;
        margin: 6px 0;
        border-radius: 8px;
        transition: background-color 0.12s ease, transform 0.06s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:hover {
        background-color: #e6f7ff;
        cursor: pointer;
        transform: translateY(-1px);
    }

    /* Title color and subtle shadow */
    h1:first-of-type {
        color: #1b6ca8;
        padding: 6px 0 12px 0;
        text-shadow: 0 1px 0 rgba(0,0,0,0.04);
    }

    /* Give main content a little breathing room */
    [data-testid="stAppViewContainer"] {
        padding-top: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

initialize_file()
df = load_data()


# ---------- SIDEBAR ----------
st.sidebar.title("Menu")
option = st.sidebar.radio(
    "Choose an action",
    [
        "Add Expense",
        "View Expenses",
        "Update Expense",
        "Delete Expense",
        "Category Summary",
        "Visualize Expenses",
    ]
)


# ---------- ADD EXPENSE ----------
if option == "Add Expense":
    st.header("➕ Add Expense")

    with st.form("add_form"):
        amount = st.number_input("Amount", min_value=0.0, step=1.0)
        category = st.text_input("Category")
        description = st.text_input("Description")
        submitted = st.form_submit_button("Add")

        if submitted:
            new_id = 1 if df.empty else df["ID"].max() + 1
            new_row = {
                "ID": new_id,
                "Amount": amount,
                "Category": category,
                "Description": description
            }
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            save_data(df)
            st.success("Expense added successfully!")


# ---------- VIEW EXPENSES ----------
elif option == "View Expenses":
    st.header("📄 All Expenses")

    if df.empty:
        st.info("No expenses found.")
    else:
        st.dataframe(df, use_container_width=True)
        st.write(f"### Total Spending: ₹{df['Amount'].sum()}")


# ---------- UPDATE EXPENSE ----------
elif option == "Update Expense":
    st.header("✏️ Update Expense")

    if df.empty:
        st.info("No expenses to update.")
    else:
        expense_id = st.selectbox("Select Expense ID", df["ID"].tolist())
        selected = df[df["ID"] == expense_id].iloc[0]

        new_amount = st.number_input("Amount", value=float(selected["Amount"]))
        new_category = st.text_input("Category", value=selected["Category"])
        new_description = st.text_input("Description", value=selected["Description"])

        if st.button("Update"):
            df.loc[df["ID"] == expense_id, ["Amount", "Category", "Description"]] = [
                new_amount, new_category, new_description
            ]
            save_data(df)
            st.success("Expense updated successfully!")


# ---------- DELETE EXPENSE ----------
elif option == "Delete Expense":
    st.header("🗑️ Delete Expense")

    if df.empty:
        st.info("No expenses to delete.")
    else:
        expense_id = st.selectbox("Select Expense ID to delete", df["ID"].tolist())

        if st.button("Delete"):
            df = df[df["ID"] != expense_id]
            save_data(df)
            st.success("Expense deleted successfully!")


# ---------- CATEGORY SUMMARY ----------
elif option == "Category Summary":
    st.header("📊 Category Summary")

    if df.empty:
        st.info("No data available.")
    else:
        summary = df.groupby("Category")["Amount"].sum().reset_index()
        st.dataframe(summary, use_container_width=True)

        highest = summary.loc[summary["Amount"].idxmax(), "Category"]
        st.write(f"### Highest Spending Category: **{highest}**")


# ---------- VISUALIZATION ----------
elif option == "Visualize Expenses":
    st.header("📈 Expense Visualizations")

    if df.empty:
        st.info("No data to visualize.")
    else:
        summary = df.groupby("Category")["Amount"].sum()

        st.subheader("Category-wise Spending (Bar Chart)")
        fig1, ax1 = plt.subplots()
        summary.plot(kind="bar", ax=ax1)
        ax1.set_xlabel("Category")
        ax1.set_ylabel("Amount")
        st.pyplot(fig1)

        st.subheader("Expense Distribution (Pie Chart)")
        fig2, ax2 = plt.subplots()
        summary.plot(kind="pie", autopct="%1.1f%%", startangle=90, ax=ax2)
        ax2.set_ylabel("")
        st.pyplot(fig2)
