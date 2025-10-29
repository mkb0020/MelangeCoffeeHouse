#POSTGRSQL PRACTICE EXERCISE

#GOALS
# Connecting to PostgreSQL
# Creating tables
# Inserting data (like adding parquet rows)
# Querying data (SELECT, WHERE, JOIN)
# Updating & deleting
# Exporting to pandas for analysis


import psycopg2
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv



# ============================================
# STEP 1: CONNECT TO POSTGRESQL
# ============================================
def ConnectToDB(): #CONNECT TO PGSQL DATABASE
    #PostgresPW = os.getenv(POSTGRES_PASSWORD)
    #PostgresPW = "MKBsql2025"
    load_dotenv()
    PostgresPW = os.getenv("POSTGRES_PASSWORD")
    if not PostgresPW:
        raise RuntimeError("Set POSTGRES_PASSWORD in .env or environment")

    try: #FOR LOCAL PGSQL
        conn = psycopg2.connect(
            host="localhost",
            database="MelangeCoffeeHouse",  # THIS WILL BE CREATED
            user="postgres",         # DEFAULS PGSQL USER
            password=PostgresPW # PGSQL PW
        )
        print("✅ Connected to PostgreSQL!")
        return conn
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None


# ============================================
# STEP 2: CREATE TABLES
# ============================================
def CreateTables(conn): #CREATE COFFEE SHOP TABLES
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS morning_regulars (
            customer_id SERIAL PRIMARY KEY,
            customer_name VARCHAR(100) NOT NULL,
            customer_email VARCHAR(100) UNIQUE,
            loyalty_points INT DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    #ORDER TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id SERIAL PRIMARY KEY,
            customer_id INT REFERENCES morning_regulars(customer_id),
            drink_selection VARCHAR(100) NOT NULL,
            drink_size VARCHAR(20),
            drink_price DECIMAL(5,2),
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    print("✅ Tables created!")
    



# ============================================
# STEP 3: INSERT DATA 
# ============================================
def AddCustomers(conn): #ADD SOME CUSTOMERS
    cursor = conn.cursor()

    morning_regulars = [
        ("Paul Atreides", "paul@email.com", 50),
        ("Duncan Idaho", "duncan@email.com", 120),
        ("Sandworm", "sandworm@email.com", 30),
        ("Princess Irulan", "princess@email.com", 200)
    ]

    for customer_name, customer_email, loyalty_points in morning_regulars:
        cursor.execute("""
            INSERT INTO morning_regulars (customer_name, customer_email, loyalty_points)
            VALUES (%s, %s, %s)
            ON CONFLICT (customer_email) DO NOTHING
        """, (customer_name, customer_email, loyalty_points))

    conn.commit()
    print("✅ Customers added!")

def AddOrders(conn): #ADD SOME ORDERS
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] > 0:
        print("ℹ️ Orders table already populated — skipping inserts")
        return

    drink_orders = [
        (1, "Spice Latte", "Large", 5.50),
        (1, "Caladan Blend", "Medium", 4.25),
        (2, "Caladan Blend", "Small", 3.00),
        (2, "Pure Spice", "XLarge", 6.00),
        (3, "Fremen Brew", "Large", 4.75),
        (4, "Spice Latte", "XLarge", 6.50),
        (4, "Arrakis Blend", "Medium", 3.50)
    ]

    for customer_id, drink_selection, drink_size, drink_price in drink_orders:
        cursor.execute("""
            INSERT INTO orders (customer_id, drink_selection, drink_size, drink_price)
            VALUES (%s, %s, %s, %s)
        """, (customer_id, drink_selection, drink_size, drink_price))

    conn.commit()
    print("✅ Orders added!")


# ============================================
# STEP 4: QUERY DATA (Like reading parquet)
# ============================================
def QueryAllCustomers(conn): # query_all_customers / SELECT - GET ALL CUSTOMERS
    """SELECT * - Get all morning_regulars"""
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM morning_regulars")
    CustomerResults = cursor.fetchall()
    
    print("\n📋 ALL CUSTOMERS:")
    for row in CustomerResults:
        print(row)
    return CustomerResults


def QueryHighValueCustomers(conn): #query_high_value_customers
    """SELECT with WHERE - morning_regulars with 100+ loyalty points"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT customer_name, customer_email, loyalty_points 
        FROM morning_regulars 
        WHERE loyalty_points >= 100
        ORDER BY loyalty_points DESC
    """)
    HighResults = cursor.fetchall()
    
    print("\n⭐ HIGH VALUE CUSTOMERS (100+ points):")
    for row in HighResults:
        print(f"{row[0]}: {row[2]} points")
    return HighResults



#_________________________________________ THIS IS WHERE YOU LEFT OFF!!! ______________________


def QueryCustomerOrders(conn): #query_customer_orders 
    """JOIN - Get morning_regulars with their orders"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.customer_name, o.drink_selection, o.drink_size, o.drink_price, o.order_date
        FROM morning_regulars c
        JOIN orders o ON c.customer_id = o.Customer_id
        ORDER BY c.customer_name, o.order_date
    """)
    OrdersResults = cursor.fetchall()
    
    print("\n☕ CUSTOMER ORDERS:")
    for row in OrdersResults:
        print(f"{row[0]} ordered {row[2]} {row[1]} for ${row[3]}")
    return OrdersResults


def AnalyzeTotalSpending(conn): #analyze_total_spending
    """AGGREGATE - Total spent per customer"""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.customer_name, COUNT(o.order_id) as num_orders, 
               SUM(o.drink_price) as total_spent
        FROM morning_regulars c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_name
        ORDER BY total_spent DESC
    """)
    results = cursor.fetchall()
    
    print("\n💰 CUSTOMER SPENDING:")
    for row in results:
        print(f"{row[0]}: {row[1]} orders, ${row[2]:.2f} total")
    return results


# ============================================
# STEP 5: EXPORT TO PANDAS (For Analysis!)
# ============================================
def ExportToPandas(conn): # export_to_pandas
    """Export SQL data to pandas DataFrame"""
    query = """
        SELECT c.customer_name, c.loyalty_points, o.drink_selection, o.drink_price
        FROM morning_regulars c
        JOIN orders o ON c.customer_id = o.customer_id
    """
    
    df = pd.read_sql_query(query, conn)
    print("\n📊 PANDAS DATAFRAME:")
    print(df.head())
    print(f"\nAverage order price: ${df['drink_price'].mean():.2f}")
    print(f"Most popular drink: {df['drink_selection'].mode()[0]}")
    return df


# ============================================
# STEP 6: UPDATE & DELETE
# ============================================
def UpdateLoyaltyPoints(conn, customer_name, new_points): #update_loyalty_points
    """UPDATE - Change customer loyalty points"""
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE morning_regulars 
        SET loyalty_points = %s 
        WHERE customer_name = %s
    """, (new_points, customer_name))
    conn.commit()
    print(f"✅ Updated {customer_name}'s points to {new_points}")


def DeleteOldOrders(conn): #delete_old_orders
    """DELETE - Remove old orders (demo only)"""
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM orders 
        WHERE order_date < NOW() - INTERVAL '30 days'
    """)
    deleted = cursor.rowcount
    conn.commit()
    print(f"🗑️ Deleted {deleted} old orders")



def DropTables(conn):
    """Drop existing tables to start fresh"""
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS orders CASCADE")
    cursor.execute("DROP TABLE IF EXISTS morning_regulars CASCADE")
    conn.commit()
    print("🗑️ Old tables dropped!")


# ============================================
# MAIN PROGRAM - RUN THE EXERCISE!
# ============================================
def main():
    print("☕ COFFEE SHOP DATABASE EXERCISE")
    print("=" * 50)
    
    conn = ConnectToDB() #CONNECT
    if not conn:
        return
    
    try: #SETUP
        DropTables(conn) 
        CreateTables(conn)
        AddCustomers(conn)
        AddOrders(conn)
        
        QueryAllCustomers(conn) #QUERIES
        QueryCustomerOrders(conn)
        QueryHighValueCustomers(conn)
        AnalyzeTotalSpending(conn)
        
        df = ExportToPandas(conn) #EXPORT TO PANDAS
        
        UpdateLoyaltyPoints(conn, "Sandworm", 75) #UPDATE EXAMPLE
        
        print("\n✅ Exercise complete! You're ready for PostgreSQL!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()
        print("🔌 Database connection closed")


if __name__ == "__main__":
    main()
