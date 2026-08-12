# Excel-Analytics-Pro
Here is a clean, professional, and well-structured `README.md` tailored specifically for your GitHub repository.

---

# 📊 Excel Analytics Dashboard Pro

A lightweight, full-stack web application built with **Flask**, **Pandas**, **Chart.js**, and **SQLite**. Upload any spreadsheet (`.xlsx`, `.xls`, or `.csv`) to instantly generate statistical summaries, dynamic visual charts, sortable table views, and maintain persistent user upload histories.

---

## ✨ Features

* **Full Dataset Analysis**: Handles full `.xlsx`, `.xls`, and `.csv` files using Pandas.
* **Instant Summaries**: Automatically computes **Sum** and **Average** for all numeric columns across all records.
* **Dynamic Visualizations**: Automatically aggregates key metrics into interactive bar charts powered by **Chart.js**.
* **Live Sorting**: Sort full-sheet data dynamically by any selected column (ascending/descending).
* **Database History Tracking**: Automatically logs upload activity (filename, total rows, column counts, and timestamps) per user in an SQLite database.
* **Secure Authentication**: Simple session-based authentication with SHA-256 hashed password storage.
* **Modern UI**: Dark-themed, responsive dashboard interface styled with **Tailwind CSS**.

---

## 🛠️ Tech Stack

* **Backend**: Python 3.x, Flask
* **Data Processing**: Pandas, OpenPyXL, NumPy
* **Database**: SQLite3
* **Frontend**: HTML5, Tailwind CSS, JavaScript (ES6+), Chart.js

---

## 📁 Project Structure

```text
excel_analytics_project/
│
├── app.py                  # Flask application & route controllers
├── database.py             # SQLite database setup, user auth, & activity history
├── excel_service.py        # Pandas data parser, summary stats, & chart generation
├── analytics.db            # SQLite database file (created automatically on run)
│
├── static/
│   └── js/
│       └── main.js         # AJAX upload requests, Chart.js rendering, & history fetching
│
└── templates/
    ├── index.html          # Main analytics dashboard & activity history table
    └── login.html          # User login & registration view

```

---

## 🚀 Getting Started

### 1. Prerequisites

Ensure you have Python 3.8+ installed on your machine.

### 2. Clone the Repository

```bash
git clone https://github.com/24r11a6695-harshitha/excel-analytics-dashboard.git
cd excel-analytics-dashboard

```

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install flask pandas openpyxl xlrd numpy

```

### 4. Run the Application

Start the Flask development server:

```bash
python app.py

```

Open your browser and navigate to:

```text
http://127.0.0.1:5000

```

---

## 📖 How to Use

1. **Register/Login**: Create an account or log in through the main landing page.
2. **Upload Dataset**: Select a standard Excel file (`.xlsx`, `.xls`) or CSV file and click **Analyze Dataset**.
3. **Explore Analytics**:
* View total row and column dimensions.
* Inspect mathematical summaries (Sum, Mean) for numerical features.
* Interact with the generated top-category bar chart.
* Sort records dynamically using the column dropdown menu.


4. **Track History**: Check the **Upload & Activity History** section to view past uploads logged in SQLite.

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.
