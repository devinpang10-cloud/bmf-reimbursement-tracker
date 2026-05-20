# BMF Reimbursement Tracker

A lightweight Streamlit app for managing club reimbursement requests in one place. The app helps a club board or finance chair collect reimbursement details, track approval progress, filter requests, and export reimbursement records for reporting or payment processing.

## Problem It Solves

Club reimbursement tracking can get messy when requests are spread across emails, forms, spreadsheets, and messages. This app centralizes the workflow so a team can quickly see who submitted a request, how much they requested, what the request is for, and whether it has been submitted, approved, paid, or rejected.

## Key Features

- Add reimbursement requests with name, email, amount, submission date, description, status, and notes.
- Update request status and internal notes after a request is submitted.
- Filter requests by name and status.
- View summary metrics for total requested, total paid, and pending requests.
- Export the currently filtered reimbursement table to CSV.
- Store data locally in `reimbursements.csv` so records persist between app sessions.

## Tech Stack

- **Python**: Core programming language.
- **Streamlit**: Web app framework for building the interactive interface.
- **Pandas**: Data handling library used to read, filter, update, and export reimbursement records.
- **CSV**: Simple local data storage format for reimbursement data.

## Project Structure

```txt
.
├── app.py
├── requirements.txt
├── reimbursements.csv
├── .gitignore
└── README.md
```

- `app.py`: Main Streamlit application.
- `requirements.txt`: Python package dependencies.
- `reimbursements.csv`: Local reimbursement data file created and updated by the app.
- `.gitignore`: Keeps local environment files and reimbursement data out of git.
- `README.md`: Project documentation.

## How To Run The App

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the Streamlit app:

```bash
streamlit run app.py
```

4. Open the local URL shown in the terminal, usually:

```txt
http://localhost:8501
```

## How Data Is Stored

The app saves reimbursement records in `reimbursements.csv`. Each row represents one reimbursement request. When a new request is added or an existing request is updated, the app rewrites the CSV file with the latest table.

Because reimbursement records can contain personal or financial information, `reimbursements.csv` is included in `.gitignore` and should not be committed to a public repository.

## Future Improvements

- Add authentication so only approved users can view or edit reimbursement data.
- Support file uploads for receipts.
- Add payment method fields such as Venmo, Zelle, or mailing address.
- Add status history so users can see when each request moved from submitted to approved to paid.
- Add charts for reimbursement totals by month or status.
- Move from CSV storage to a database such as SQLite for stronger data validation and multi-user use.
- Add automated email notifications when a reimbursement status changes.
