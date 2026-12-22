# Shop Stock & Billing Tracker

A simple web app built for a small shop in Tamil Nadu using **Python**, **Streamlit**, **pandas**, and **SQLite**. It helps you track items in stock, record daily sales, spot low-stock items early, and review sales reports.

---

## Features

- **Add Item:** Save new products with name, price (Rs.), starting stock, and low-stock limit (default `10`).
- **Sell:** Pick an item, enter the quantity, automatically calculate the total bill, and reduce stock. Refuses sales when stock is not enough.
- **Stock:** View all items in a table. Items below their low-stock limit are highlighted in light red with a `LOW STOCK` status and a warning banner at the top.
- **Reports:** See today's total sales, a table of recent sales (newest first), and a bar chart of sales by item (Rs.).
- **CSV Export:** Download all sales records as `sales_report.csv` from the Reports page.
- **Input Validation:** Blocks empty names, duplicate item names (ignoring upper/lower case), negative numbers, and zero/negative sale quantities with friendly error messages.

---

## Project Structure

```text
shop-tracker/
  db.py            # All SQLite database code and helper functions
  app.py           # Streamlit web interface (4 sidebar pages)
  requirements.txt # Python libraries needed to run the app
  .gitignore       # Keeps database files (*.db) and venv/ out of GitHub
  README.md        # Project guide (this file)
```

---

## Installation Steps

1. Open your terminal and go to the project folder:
   ```bash
   cd shop-tracker
   ```

2. *(Recommended)* Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   *(On Windows, activate with `venv\Scripts\activate`.)*

3. Install the required libraries:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run the App

1. Start the Streamlit app:
   ```bash
   streamlit run app.py
   ```

2. Open the local URL shown in your terminal (usually **http://localhost:8501**) in your browser.

3. *(Optional)* To run the standalone database test without starting the web app:
   ```bash
   python3 db.py
   ```
   This uses a separate `test_shop.db` file so your real `shop.db` data stays safe.

---

## Screenshots

> **Placeholder:** Add screenshots of your app here after taking them!
>
> - `Add Item` page: `![Add Item Page](screenshots/add-item.png)`
> - `Sell` page: `![Sell Page](screenshots/sell.png)`
> - `Stock` page (with low-stock warning): `![Stock Page](screenshots/stock.png)`
> - `Reports` page (total sales, table, CSV button, bar chart): `![Reports Page](screenshots/reports.png)`
