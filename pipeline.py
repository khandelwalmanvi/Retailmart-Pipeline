import pandas as pd
import numpy as np
import sqlite3
import os

# TASK 1: DATA INGESTION

def task1_load_data():
    print("=" * 60)
    print("TASK 1: DATA INGESTION")
    print("=" * 60)

    # 1. Load all 3 CSV files
    sales_df = pd.read_csv("sales_data.csv")
    products_df = pd.read_csv("products.csv")
    stores_df = pd.read_csv("stores.csv")

    # Print shape and first 5 rows
    print("\n--- sales_data.csv ---")
    print("Shape:", sales_df.shape)
    print(sales_df.head())

    print("\n--- products.csv ---")
    print("Shape:", products_df.shape)
    print(products_df.head())

    print("\n--- stores.csv ---")
    print("Shape:", stores_df.shape)
    print(stores_df.head())

    # 2. Missing values check
    print("\n--- Missing Values Summary ---")
    print("\nSales Data Nulls:\n", sales_df.isnull().sum())
    print("\nProducts Data Nulls:\n", products_df.isnull().sum())
    print("\nStores Data Nulls:\n", stores_df.isnull().sum())

    return sales_df, products_df, stores_df


# TASK 2: DATA CLEANING

def task2_clean_data(sales_df):
    print("\n" + "=" * 60)
    print("TASK 2: DATA CLEANING")
    print("=" * 60)

    # 3. Remove duplicates
    before = len(sales_df)
    sales_df = sales_df.drop_duplicates()
    after = len(sales_df)
    print(f"\nDuplicates Found & Removed: {before - after}")

    # 4. Fill missing quantity with 0, drop rows where amount is NULL
    sales_df['quantity'] = sales_df['quantity'].fillna(0)
    sales_df = sales_df.dropna(subset=['amount'])
    print("After cleaning - Shape:", sales_df.shape)

    # 5. Convert data types
    sales_df['sale_date'] = pd.to_datetime(sales_df['sale_date'])
    sales_df['amount'] = sales_df['amount'].astype(float)
    print("\nData Types after conversion:")
    print(sales_df.dtypes)

    return sales_df

# TASK 3: DATA TRANSFORMATION

def task3_transform_data(sales_df, products_df, stores_df):
    print("\n" + "=" * 60)
    print("TASK 3: DATA TRANSFORMATION")
    print("=" * 60)

    # 6. Merge all 3 DataFrames
    merged_df = sales_df.merge(products_df, on='product_id', how='left')
    merged_df = merged_df.merge(stores_df, on='store_id', how='left')
    print("\nFinal Merged DataFrame:")
    print(merged_df)

    # 7. Add total_revenue column = quantity × price
    merged_df['total_revenue'] = merged_df['quantity'] * merged_df['price']

    # NumPy calculations
    print("\n--- total_revenue Stats (NumPy) ---")
    print("Mean:", np.mean(merged_df['total_revenue']))
    print("Max:", np.max(merged_df['total_revenue']))
    print("Min:", np.min(merged_df['total_revenue']))

    # 8. Group by city, total revenue per city
    city_revenue = (merged_df.groupby('city')['total_revenue']
                    .sum()
                    .reset_index()
                    .sort_values('total_revenue', ascending=False))
    print("\n--- Total Revenue per City (Descending) ---")
    print(city_revenue)

    return merged_df


# TASK 4: DATA LOADING (SQL)

def task4_load_to_db(merged_df):
    print("\n" + "=" * 60)
    print("TASK 4: DATA LOADING TO SQLite")
    print("=" * 60)

    # 9. Load into SQLite database
    conn = sqlite3.connect("retailmart.db")
    merged_df.to_sql('retail_sales', conn, if_exists='replace', index=False)
    print("Data loaded into 'retail_sales' table successfully!")

    # 10. Top 3 best-selling products by total quantity
    query_top3 = """
        SELECT product_name, SUM(quantity) AS total_quantity
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_quantity DESC
        LIMIT 3
    """
    top3 = pd.read_sql_query(query_top3, conn)
    print("\n--- Top 3 Best-Selling Products ---")
    print(top3)

    return conn


# TASK 5: REPORTING & INSIGHTS

def task5_reporting(conn, merged_df):
    print("\n" + "=" * 60)
    print("TASK 5: REPORTING & INSIGHTS")
    print("=" * 60)

    # 11. Total revenue per store per day
    query_store_day = """
        SELECT store_name, sale_date, SUM(total_revenue) AS daily_revenue
        FROM retail_sales
        GROUP BY store_name, sale_date
        ORDER BY store_name, sale_date
    """
    store_day = pd.read_sql_query(query_store_day, conn)
    print("\n--- Total Revenue per Store per Day ---")
    print(store_day)

    # 12. Summary Report
    total_transactions = len(merged_df)
    total_revenue = merged_df['total_revenue'].sum()
    top_city = (merged_df.groupby('city')['total_revenue']
                .sum().idxmax())
    top_product = (merged_df.groupby('product_name')['quantity']
                   .sum().idxmax())

    print("\n========== SUMMARY REPORT ==========")
    print(f"Total Transactions  : {total_transactions}")
    print(f"Total Revenue       : ₹{total_revenue:,.2f}")
    print(f"Top Selling City    : {top_city}")
    print(f"Top Selling Product : {top_product}")
    print("=====================================")


# TASK 6: PIPELINE FUNCTION WITH ERROR HANDLING

def run_pipeline():
    print("\n🚀 STARTING RETAILMART DATA PIPELINE...\n")

    try:
        # Step 1: Load
        sales_df, products_df, stores_df = task1_load_data()
    except FileNotFoundError as e:
        print(f"❌ ERROR: File not found! - {e}")
        print("Please make sure all CSV files are in the correct folder.")
        return

    try:
        # Step 2: Clean
        sales_df = task2_clean_data(sales_df)
    except Exception as e:
        print(f"❌ ERROR during Data Cleaning: {e}")
        return

    try:
        # Step 3: Transform
        merged_df = task3_transform_data(sales_df, products_df, stores_df)
    except Exception as e:
        print(f"❌ ERROR during Data Transformation: {e}")
        return

    try:
        # Step 4: Load to DB
        conn = task4_load_to_db(merged_df)
    except Exception as e:
        print(f"❌ ERROR during Database Loading: {e}")
        return

    try:
        # Step 5: Report
        task5_reporting(conn, merged_df)
        conn.close()
    except Exception as e:
        print(f"❌ ERROR during Reporting: {e}")
        return

    print("\n✅ PIPELINE COMPLETED SUCCESSFULLY!")


# MAIN - Pipeline chalao

if __name__ == "__main__":
    run_pipeline()