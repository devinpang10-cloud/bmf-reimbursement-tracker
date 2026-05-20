from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st


DATA_FILE = Path("reimbursements.csv")
STATUSES = ["Submitted", "Under Review", "Approved", "Paid", "Rejected"]
COLUMNS = [
    "request_id",
    "submitted_on",
    "name",
    "email",
    "amount",
    "description",
    "status",
    "notes",
]


def load_data() -> pd.DataFrame:
    if DATA_FILE.exists():
        data = pd.read_csv(DATA_FILE)
        if "name" not in data.columns and "member" in data.columns:
            data["name"] = data["member"]
        for column in COLUMNS:
            if column not in data.columns:
                data[column] = ""
        data = data[COLUMNS]
        data["amount"] = pd.to_numeric(data["amount"], errors="coerce").fillna(0.0)
        text_columns = [column for column in COLUMNS if column != "amount"]
        data[text_columns] = data[text_columns].fillna("")
        return data

    return pd.DataFrame(columns=COLUMNS)


def save_data(data: pd.DataFrame) -> None:
    data.to_csv(DATA_FILE, index=False)


def next_request_id(data: pd.DataFrame) -> int:
    if data.empty:
        return 1
    return int(pd.to_numeric(data["request_id"], errors="coerce").fillna(0).max()) + 1


def filter_options(data: pd.DataFrame, column: str) -> list[str]:
    values = data[column].dropna().astype(str).str.strip()
    return sorted(value for value in values.unique() if value)


def apply_filters(data: pd.DataFrame) -> pd.DataFrame:
    with st.sidebar:
        st.header("Filters")
        name = st.selectbox("Name", ["All", *filter_options(data, "name")])
        status = st.selectbox("Status", ["All", *STATUSES])

    filtered = data.copy()
    if name != "All":
        filtered = filtered[filtered["name"] == name]
    if status != "All":
        filtered = filtered[filtered["status"] == status]
    return filtered


def add_request_form(data: pd.DataFrame) -> None:
    with st.form("add-request", clear_on_submit=True):
        st.subheader("Add Reimbursement Request")
        left, right = st.columns(2)
        with left:
            name = st.text_input("Name")
            email = st.text_input("Email")
        with right:
            amount = st.number_input("Amount", min_value=0.0, step=1.0, format="%.2f")
            submitted_on = st.date_input("Submitted On", value=date.today())
            status = st.selectbox("Initial Status", STATUSES)

        description = st.text_area("Description")
        notes = st.text_area("Internal Notes")
        submitted = st.form_submit_button("Add Request", type="primary")

    if submitted:
        if not name.strip() or amount <= 0:
            st.error("Name and a positive amount are required.")
            return

        new_request = pd.DataFrame(
            [
                {
                    "request_id": next_request_id(data),
                    "submitted_on": submitted_on.isoformat(),
                    "name": name.strip(),
                    "email": email.strip(),
                    "amount": amount,
                    "description": description.strip(),
                    "status": status,
                    "notes": notes.strip(),
                }
            ]
        )
        save_data(pd.concat([data, new_request], ignore_index=True))
        st.success("Request added.")
        st.rerun()


def status_editor(data: pd.DataFrame) -> None:
    st.subheader("Update Status")
    if data.empty:
        st.info("Add a request to begin tracking statuses.")
        return

    options = {
        f"#{row.request_id} - {row['name']} (${row.amount:,.2f})": index
        for index, row in data.iterrows()
    }
    selected = st.selectbox("Request", list(options.keys()))
    selected_index = options[selected]
    current = data.loc[selected_index]

    with st.form("update-status"):
        status = st.selectbox(
            "Status",
            STATUSES,
            index=STATUSES.index(current["status"]) if current["status"] in STATUSES else 0,
        )
        notes = st.text_area("Notes", value=str(current.get("notes", "")))
        submitted = st.form_submit_button("Update Request", type="primary")

    if submitted:
        data.loc[selected_index, "status"] = status
        data.loc[selected_index, "notes"] = notes.strip()
        save_data(data)
        st.success("Request updated.")
        st.rerun()


def show_summary(data: pd.DataFrame) -> None:
    total_requested = data["amount"].sum() if not data.empty else 0.0
    total_paid = data.loc[data["status"] == "Paid", "amount"].sum() if not data.empty else 0.0
    pending_count = data[data["status"].isin(["Submitted", "Under Review", "Approved"])].shape[0]

    one, two, three = st.columns(3)
    one.metric("Total Requested", f"${total_requested:,.2f}")
    two.metric("Total Paid", f"${total_paid:,.2f}")
    three.metric("Pending Requests", pending_count)


def main() -> None:
    st.set_page_config(page_title="BMF Reimbursement Tracker", layout="wide")
    st.title("BMF Reimbursement Tracker")

    data = load_data()
    show_summary(data)

    add_tab, manage_tab = st.tabs(["Requests", "Add / Update"])

    with add_tab:
        filtered = apply_filters(data)
        st.subheader("Requests")
        st.dataframe(
            filtered.sort_values(["submitted_on", "request_id"], ascending=[False, False]),
            hide_index=True,
            use_container_width=True,
        )
        st.download_button(
            "Export Filtered CSV",
            data=filtered.to_csv(index=False).encode("utf-8"),
            file_name="reimbursement_requests.csv",
            mime="text/csv",
        )

    with manage_tab:
        add_request_form(data)
        st.divider()
        status_editor(data)


if __name__ == "__main__":
    main()
