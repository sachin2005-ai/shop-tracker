import sqlite3

# Name of the database file that will be created
DB_NAME = "shop.db"


def get_connection():
    # Open a connection to the SQLite database file
    return sqlite3.connect(DB_NAME)


def create_tables():
    # Connect to the database
    conn = get_connection()
    cursor = conn.cursor()

    # Create the 'items' table if it does not exist yet
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            low_stock_limit INTEGER DEFAULT 10
        )
    """)

    # Create the 'sales' table if it does not exist yet
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total REAL NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (item_id) REFERENCES items (id)
        )
    """)

    # Save changes and close the connection
    conn.commit()
    conn.close()


def add_item(name, price, stock, low_stock_limit=10):
    # Remove extra spaces at the start and end of the name
    clean_name = name.strip()

    # Check for empty name
    if clean_name == "":
        return False, "Please enter an item name. It cannot be empty."

    # Check for invalid or negative numbers
    if price <= 0:
        return False, "Price must be greater than 0."
    if stock < 0:
        return False, "Starting stock cannot be negative."
    if low_stock_limit < 0:
        return False, "Low stock limit cannot be negative."

    conn = get_connection()
    cursor = conn.cursor()

    # Check if an item with the same name already exists (ignores upper/lower case)
    cursor.execute("SELECT id FROM items WHERE LOWER(name) = LOWER(?)", (clean_name,))
    existing_item = cursor.fetchone()
    if existing_item is not None:
        conn.close()
        return False, f"'{clean_name}' already exists! Please use a different name."

    # Insert a new item into the 'items' table
    # The ? symbols are safe placeholders for our values
    cursor.execute(
        "INSERT INTO items (name, price, stock, low_stock_limit) VALUES (?, ?, ?, ?)",
        (clean_name, price, stock, low_stock_limit),
    )

    conn.commit()
    conn.close()
    return True, f"Added '{clean_name}' to stock!"


def get_items():
    conn = get_connection()
    cursor = conn.cursor()

    # Read all items from the table, sorted by id
    cursor.execute("SELECT id, name, price, stock, low_stock_limit FROM items ORDER BY id")
    rows = cursor.fetchall()

    conn.close()
    return rows


def record_sale(item_id, quantity):
    # Check that quantity is a positive number
    if quantity <= 0:
        return False, "Quantity to sell must be at least 1."

    conn = get_connection()
    cursor = conn.cursor()

    # Step 1: Find the item's price and current stock
    cursor.execute("SELECT name, price, stock FROM items WHERE id = ?", (item_id,))
    item = cursor.fetchone()

    # If no item matches that id, stop and refuse the sale
    if item is None:
        conn.close()
        return False, "Item not found."

    name, price, current_stock = item

    # Step 2: Check if there is enough stock to sell
    if quantity > current_stock:
        conn.close()
        return False, f"Not enough stock for {name}. Only {current_stock} left."

    # Step 3: Calculate total bill and new stock
    total = price * quantity
    new_stock = current_stock - quantity

    # Step 4: Reduce stock in the 'items' table
    cursor.execute("UPDATE items SET stock = ? WHERE id = ?", (new_stock, item_id))

    # Step 5: Save the sale in the 'sales' table with today's date and time
    cursor.execute(
        "INSERT INTO sales (item_id, quantity, total, date) VALUES (?, ?, ?, datetime('now', 'localtime'))",
        (item_id, quantity, total),
    )

    conn.commit()
    conn.close()
    return True, f"Sale recorded for {name}! Total: Rs. {total:.2f}"


def get_sales():
    conn = get_connection()
    cursor = conn.cursor()

    # Join sales with items so we can also see each item's name
    cursor.execute("""
        SELECT sales.id, sales.item_id, items.name, sales.quantity, sales.total, sales.date
        FROM sales
        JOIN items ON sales.item_id = items.id
        ORDER BY sales.id DESC
    """)
    rows = cursor.fetchall()

    conn.close()
    return rows


# This block only runs when you run: python3 db.py
if __name__ == "__main__":
    # Use a separate file so real shop data is never touched
    DB_NAME = "test_shop.db"

    create_tables()

    # Clear old test rows so you can run this test many times safely
    conn = get_connection()
    conn.execute("DELETE FROM sales")
    conn.execute("DELETE FROM items")
    conn.commit()
    conn.close()

    # 1. Add sample items for a small Tamil Nadu shop
    add_item("Ponni Rice (1kg)", 65.0, 20)
    add_item("Toor Dal (500g)", 85.0, 8, low_stock_limit=10)

    print("Items after adding:")
    items = get_items()
    for item in items:
        print(item)

    # Get the real id of Ponni Rice from the first row
    rice_id = items[0][0]

    # 2. Record a valid sale (selling 3 bags of rice)
    ok, msg = record_sale(rice_id, 3)
    print("\nValid sale:", ok, "-", msg)

    # 3. Try to sell more than available stock (should be refused)
    ok, msg = record_sale(rice_id, 50)
    print("Oversell test:", ok, "-", msg)

    # 4. Print updated items and sales
    print("\nItems after sale (rice stock should be 17):")
    for item in get_items():
        print(item)

    print("\nRecorded sales:")
    for sale in get_sales():
        print(sale)

    # 5. Test validation checks (should all be refused)
    print("\nValidation tests:")
    print("Empty name:", add_item("   ", 10.0, 5))
    print("Duplicate name:", add_item("ponni rice (1kg)", 65.0, 10))
    print("Negative price:", add_item("Sugar (1kg)", -45.0, 10))
    print("Negative stock:", add_item("Sugar (1kg)", 45.0, -5))
    print("Zero quantity sale:", record_sale(rice_id, 0))
