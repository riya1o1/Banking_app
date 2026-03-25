# # -----------------------------
# # IMPORTS
# # -----------------------------
# from langchain_community.document_loaders import TextLoader
# from langchain_text_splitters import CharacterTextSplitter
# from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import HuggingFaceEmbeddings
# import mysql.connector
# import re

# # -----------------------------
# # MYSQL CONFIG
# # -----------------------------
# DB_HOST = "localhost"
# DB_USER = "root"
# DB_PASSWORD = "riya@2005123"
# DB_NAME = "bankdb"

# def get_connection():
#     return mysql.connector.connect(
#         host=DB_HOST,
#         user=DB_USER,
#         password=DB_PASSWORD,
#         database=DB_NAME
#     )

# # -----------------------------
# # DATABASE FUNCTIONS
# # -----------------------------
# def get_customer_id(name):
#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("SELECT id FROM customers WHERE name=%s", (name,))
#     result = cursor.fetchone()

#     conn.close()
#     return result[0] if result else None


# def get_balance(name):
#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("SELECT balance FROM customers WHERE name=%s", (name,))
#     result = cursor.fetchone()

#     conn.close()

#     if result:
#         return f"Your balance is ₹{result[0]}"
#     return "User not found"


# def update_balance(name, amount, transaction_type):
#     conn = get_connection()
#     cursor = conn.cursor()

#     customer_id = get_customer_id(name)

#     if not customer_id:
#         return "User not found"

#     # Get current balance
#     cursor.execute("SELECT balance FROM customers WHERE id=%s", (customer_id,))
#     balance = cursor.fetchone()[0]

#     # Check insufficient funds
#     if transaction_type == "debit" and amount > balance:
#         conn.close()
#         return "Insufficient balance"

#     # Update balance
#     if transaction_type == "credit":
#         new_balance = balance + amount
#     else:
#         new_balance = balance - amount

#     # Update DB
#     cursor.execute(
#         "UPDATE customers SET balance=%s WHERE id=%s",
#         (new_balance, customer_id)
#     )

#     # Insert transaction
#     cursor.execute(
#         "INSERT INTO transactions (customer_id, amount, type) VALUES (%s, %s, %s)",
#         (customer_id, amount, transaction_type)
#     )

#     conn.commit()
#     conn.close()

#     return f" {'Credit' if transaction_type=='credit' else 'Debit'} successful. New balance: ₹{new_balance}"


# def get_transactions(name, limit=None):
#     conn = get_connection()
#     cursor = conn.cursor()

#     query = """
#         SELECT t.amount, t.type
#         FROM transactions t
#         JOIN customers c ON t.customer_id = c.id
#         WHERE c.name = %s
#         ORDER BY t.id DESC
#     """

#     if limit:
#         query += f" LIMIT {limit}"

#     cursor.execute(query, (name,))
#     results = cursor.fetchall()
#     conn.close()

#     if results:
#         return "\n".join([
#             f"{'Deposited' if t[1]=='credit' else 'Withdrawn'}: ₹{t[0]}"
#             for t in results
#         ])

#     return "No transactions found"

# # -----------------------------
# # LOGIN FUNCTION
# # -----------------------------
# def login():
#     name = input("Enter your name: ")

#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("SELECT name FROM customers WHERE name=%s", (name,))
#     result = cursor.fetchone()

#     conn.close()

#     if result:
#         print(f"Welcome {name}")
#         return name
#     else:
#         print("User not found. Try again.")
#         return None

# # -----------------------------
# # LOAD FAQ DATA (RAG)
# # -----------------------------
# loader = TextLoader("bank_faq.txt")
# documents = loader.load()

# text_splitter = CharacterTextSplitter(chunk_size=100, chunk_overlap=10)
# docs = text_splitter.split_documents(documents)

# embeddings = HuggingFaceEmbeddings(
#     model_name="sentence-transformers/all-mpnet-base-v2"
# )

# db = FAISS.from_documents(docs, embeddings)
# retriever = db.as_retriever()

# # -----------------------------
# # CHATBOT LOGIC
# # -----------------------------
# def chatbot(query, current_user):

#     query = query.lower()

#     # BALANCE
#     if "balance" in query:
#         return get_balance(current_user)

#     # TRANSACTIONS
#     elif "transaction" in query:
#         match = re.search(r"\d+", query)

#         if match:
#             return get_transactions(current_user, int(match.group()))

#         return get_transactions(current_user)

#     # DEPOSIT → CREDIT
#     elif "deposit" in query:
#         match = re.search(r"\d+", query)

#         if match:
#             return update_balance(current_user, int(match.group()), "credit")

#         return "Please specify amount to deposit"

#     # WITHDRAW → DEBIT
#     elif "withdraw" in query:
#         match = re.search(r"\d+", query)

#         if match:
#             return update_balance(current_user, int(match.group()), "debit")

#         return "Please specify amount to withdraw"

#     # FAQ (RAG)
#     docs = retriever.invoke(query)

#     if not docs:
#         return "Sorry, I don't know."

#     return docs[0].page_content


# # -----------------------------
# # RUN APPLICATION
# # -----------------------------
# print("Banking Chatbot with Dynamic Transactions + RAG")

# current_user = None
# while not current_user:
#     current_user = login()

# while True:
#     query = input("You: ")

#     if query.lower() == "exit":
#         print("Thank you for using Banking Chatbot")
#         break

#     response = chatbot(query, current_user)
#     print("Bot:", response)




# -----------------------------
# IMPORTS
# -----------------------------
import re
from auth import create_token, verify_token
from db import get_balance, update_balance, get_transactions, get_customer_id

# -----------------------------
# LOGIN FUNCTION (JWT BASED)
# -----------------------------
def login():
    name = input("Enter your name: ")

    # Check if user exists
    if get_customer_id(name):
        token = create_token(name)

        print("\nLogin successful!")
        print("Your session token (valid for 1 hour):")
        print(token)
        print("-" * 50)

        return token
    else:
        print("User not found. Try again.\n")
        return None


# -----------------------------
# CHATBOT LOGIC
# -----------------------------
def chatbot(query, token):

    # Verify JWT token
    current_user = verify_token(token)

    if not current_user:
        return "Session expired or invalid token. Please login again."

    query = query.lower()

    # -----------------------------
    # BALANCE CHECK
    # -----------------------------
    if "balance" in query:
        return get_balance(current_user)

    # -----------------------------
    # TRANSACTIONS
    # -----------------------------
    elif "transaction" in query:
        match = re.search(r"\d+", query)

        if match:
            return get_transactions(current_user, int(match.group()))

        return get_transactions(current_user)

    # -----------------------------
    # DEPOSIT (CREDIT)
    # -----------------------------
    elif "deposit" in query:
        match = re.search(r"\d+", query)

        if match:
            amount = int(match.group())
            return update_balance(current_user, amount, "credit")

        return "Please specify amount to deposit (e.g., deposit 5000)"

    # -----------------------------
    # WITHDRAW (DEBIT)
    # -----------------------------
    elif "withdraw" in query:
        match = re.search(r"\d+", query)

        if match:
            amount = int(match.group())
            return update_balance(current_user, amount, "debit")

        return "Please specify amount to withdraw (e.g., withdraw 2000)"

    # -----------------------------
    # DEFAULT RESPONSE
    # -----------------------------
    return "Sorry, I didn't understand that. Try: balance / deposit / withdraw / transactions"


# -----------------------------
# MAIN APPLICATION
# -----------------------------
def main():
    print("=" * 50)
    print("Secure Banking Chatbot (JWT Enabled)")
    print("=" * 50)

    token = None

    # Login loop
    while not token:
        token = login()

    # Chat loop
    while True:
        query = input("\nYou: ")

        if query.lower() == "exit":
            print("Thank you for using Banking Chatbot")
            break

        response = chatbot(query, token)
        print("Bot:", response)


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    main()