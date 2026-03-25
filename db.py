# -----------------------------
# IMPORTS
# -----------------------------
import mysql.connector

# -----------------------------
# MYSQL CONFIG
# -----------------------------
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "riya@2005123"
DB_NAME = "bankdb"

# -----------------------------
# CONNECTION
# -----------------------------
def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


# -----------------------------
# GET CUSTOMER ID
# -----------------------------
def get_customer_id(name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM customers WHERE name=%s", (name,))
    result = cursor.fetchone()

    conn.close()
    return result[0] if result else None


# -----------------------------
# GET BALANCE
# -----------------------------
def get_balance(name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT balance FROM customers WHERE name=%s", (name,))
    result = cursor.fetchone()

    conn.close()

    if result:
        return f"Your balance is ₹{result[0]}"
    return "User not found"


# -----------------------------
# UPDATE BALANCE (CREDIT/DEBIT)
# -----------------------------
def update_balance(name, amount, transaction_type):
    conn = get_connection()
    cursor = conn.cursor()

    customer_id = get_customer_id(name)

    if not customer_id:
        return "User not found"

    # Get current balance
    cursor.execute("SELECT balance FROM customers WHERE id=%s", (customer_id,))
    balance = cursor.fetchone()[0]

    # Check insufficient funds
    if transaction_type == "debit" and amount > balance:
        conn.close()
        return "Insufficient balance"

    # Calculate new balance
    if transaction_type == "credit":
        new_balance = balance + amount
    else:
        new_balance = balance - amount

    # Update balance
    cursor.execute(
        "UPDATE customers SET balance=%s WHERE id=%s",
        (new_balance, customer_id)
    )

    # Insert transaction record
    cursor.execute(
        "INSERT INTO transactions (customer_id, amount, type) VALUES (%s, %s, %s)",
        (customer_id, amount, transaction_type)
    )

    conn.commit()
    conn.close()

    return f"{'Credit' if transaction_type=='credit' else 'Debit'} successful. New balance: ₹{new_balance}"


# -----------------------------
# GET TRANSACTIONS
# -----------------------------
def get_transactions(name, limit=None):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT t.amount, t.type
        FROM transactions t
        JOIN customers c ON t.customer_id = c.id
        WHERE c.name = %s
        ORDER BY t.id DESC
    """

    if limit:
        query += f" LIMIT {limit}"

    cursor.execute(query, (name,))
    results = cursor.fetchall()

    conn.close()

    if results:
        return "\n".join([
            f"{'Deposited' if t[1]=='credit' else 'Withdrawn'}: ₹{t[0]}"
            for t in results
        ])

    return "No transactions found"

# -----------------------------
# ADD NEW CUSTOMER
# -----------------------------
def add_customer(name, balance):
    conn = get_connection()
    cursor = conn.cursor()

    # Check if already exists
    cursor.execute("SELECT id FROM customers WHERE name=%s", (name,))
    if cursor.fetchone():
        conn.close()
        return "User already exists"

    # Insert new customer
    cursor.execute(
        "INSERT INTO customers (name, balance) VALUES (%s, %s)",
        (name, balance)
    )

    conn.commit()
    conn.close()

    return "Customer created successfully"