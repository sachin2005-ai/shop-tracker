import streamlit as st
import pandas as pd
import db

# Make sure the database tables exist before the app runs
db.create_tables()

# Main title shown at the top of the app
st.title("Shop Stock & Billing Tracker")

# Sidebar menu to switch between pages
page = st.sidebar.radio("Menu", ["Add Item", "Sell", "Stock", "Reports"])

# ---------------- PAGE 1: ADD ITEM ----------------
if page == "Add Item":
    st.header("Add New Item")

    # Input boxes for the new item details
    name = st.text_input("Item Name (e.g., Ponni Rice 1kg)")
    price = st.number_input("Price (Rs.)", min_value=0.0, value=0.0, step=1.0)
    stock = st.number_input("Starting Stock", min_value=0, value=0, step=1)
    low_stock_limit = st.number_input("Low Stock Limit", min_value=0, value=10, step=1)

    # Validate and save the item when the button is clicked
    if st.button("Add Item"):
        ok, message = db.add_item(name, price, int(stock), int(low_stock_limit))

        if ok:
            st.success(message)
        else:
            st.error(message)

# ---------------- PAGE 2: SELL ----------------
elif page == "Sell":
    st.header("Sell an Item")

    # Load all items from the database
    items = db.get_items()

    if len(items) == 0:
        st.info("No items found. Please add an item on the 'Add Item' page first.")
    else:
        # Build a dictionary: friendly text label -> item id
        item_map = {}
        for item in items:
            item_id = item[0]
            item_name = item[1]
            item_price = item[2]
            item_stock = item[3]
            label = f"{item_name} (Rs. {item_price:.2f} | Stock: {item_stock})"
            item_map[label] = item_id

        # Dropdown to pick which item the customer is buying
        selected_label = st.selectbox("Choose Item", list(item_map.keys()))
        quantity = st.number_input("Quantity to Sell", min_value=1, value=1, step=1)

        # Record the sale when the button is clicked
        if st.button("Record Sale"):
            selected_id = item_map[selected_label]
            ok, message = db.record_sale(selected_id, int(quantity))

            if ok:
                st.success(message)
            else:
                st.error(message)

# ---------------- PAGE 3: STOCK ----------------
elif page == "Stock":
    st.header("Current Stock")

    # Load all items from the database
    items = db.get_items()

    if len(items) == 0:
        st.info("No items in stock yet. Add some on the 'Add Item' page.")
    else:
        # Turn the list of rows into a table using pandas
        columns = ["ID", "Name", "Price (Rs.)", "Stock", "Low Stock Limit"]
        df = pd.DataFrame(items, columns=columns)

        # Find items whose stock is below their low stock limit
        low_stock_items = []
        statuses = []
        for item in items:
            item_name = item[1]
            item_stock = item[3]
            item_limit = item[4]

            if item_stock < item_limit:
                low_stock_items.append(f"{item_name} ({item_stock} left, limit {item_limit})")
                statuses.append("LOW STOCK")
            else:
                statuses.append("OK")

        # Add the Status column to the table
        df["Status"] = statuses

        # Show a clear warning box if any item is low on stock
        if len(low_stock_items) > 0:
            st.warning("Low stock alert! Please restock: " + ", ".join(low_stock_items))

        # Highlight low-stock rows in light red
        def highlight_low_stock(row):
            if row["Stock"] < row["Low Stock Limit"]:
                return ["background-color: #ffcccc; color: black"] * len(row)
            return [""] * len(row)

        styled_df = df.style.apply(highlight_low_stock, axis=1)

        # Show the styled table on the page
        st.dataframe(styled_df)

# ---------------- PAGE 4: REPORTS ----------------
elif page == "Reports":
    st.header("Sales Reports")

    # Load all sales from the database (newest first)
    sales = db.get_sales()

    if len(sales) == 0:
        st.info("No sales recorded yet. Make a sale on the 'Sell' page first.")
    else:
        # Turn the sales list into a table using pandas
        columns = ["Sale ID", "Item ID", "Item", "Quantity", "Total (Rs.)", "Date"]
        df = pd.DataFrame(sales, columns=columns)

        # Get today's date in YYYY-MM-DD format
        today = pd.Timestamp.now().strftime("%Y-%m-%d")

        # Filter only today's sales and add up the total amount
        today_sales = df[df["Date"].str.startswith(today)]
        today_total = today_sales["Total (Rs.)"].sum()

        # Show today's total sales as a big number card
        st.metric("Today's Total Sales", f"Rs. {today_total:.2f}")

        # Show a table of recent sales
        st.subheader("Recent Sales")
        st.dataframe(df)

        # Convert the sales table to CSV text for downloading
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Sales as CSV",
            data=csv_data,
            file_name="sales_report.csv",
            mime="text/csv",
        )

        # Add up total sales (Rs.) for each item and draw a bar chart
        st.subheader("Sales by Item (Rs.)")
        sales_by_item = df.groupby("Item")["Total (Rs.)"].sum()
        st.bar_chart(sales_by_item)
