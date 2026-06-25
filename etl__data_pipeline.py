# Importing required libraries such as os, numpy, pandas

import os
import numpy as np
import pandas as pd


# Defining folder paths matching project directory layout

RAW_DATA_PATH = "Sample - Superstore.csv" # downloading raw data from downloaded .csv file
OUTPUT_DIRECTORY = "data/"
os.makedirs(OUTPUT_DIRECTORY,exist_ok=True) # Creating directory if not exists

print(" Starting ETL (Extract, Transform, Load) and Data Normalization Pipeline....")


# Loading the raw dataset to perform necessary operation

try: 
    dataframe_raw = pd.read_csv(RAW_DATA_PATH,encoding="windows-1252") #Using windows-1252 encoding because many Superstore files have special characters that cause UTF-8 errors.
except FileNotFoundError:
    print(
        f"Error: Could not find '{RAW_DATA_PATH}'. Place the source data CSV file in root folder.  "
    )
    exit()

# Removing any extra spaces from column names

dataframe_raw.columns = dataframe_raw.columns.str.strip()

# --------------------------------------------------------------
# Manual data entry for independent entity - SALES REPRESENTATIVES
#----------------------------------------------------------------

print(" Entering Sales Representatives .. !")

# Defining At least 3 representatives per territory 

reps_data = {
    "rep_name" : [
        "Amit Sharma",
        "Priya patel",
        "Rohan Das",
        "John Deo",
        "Sarah Conner",
        "Michael Scott",
        "Vikram Mallhotra",
        "Neha Gupta",
        "Ananya Reddy",
        "David Miller",
        "Jessica Taylor",
        "James Roger",
    ],
    "territory":[
        "East",
        "Central",
        "Central",
        "West",
        "East",
        "South",
        "West",
        "South",
        "Central",
        "Central",
        "East",
        "East",
    ],

}

# Creating Data Frame for Sales Representatives 

df_reps = pd.DataFrame(reps_data)
df_reps.index +=1 # Setting the starting ID(Index) at 1 instead of 0 .
df_reps.index.name = "rep_id" # Giving a name to index column
df_reps = df_reps.reset_index() # Resets index so rep_id becomes a proper column. 



#------------------------------------------------------------------
# Clean & Extract Customers Dimension (Column)
#-------------------------------------------------------------------
print("Extracting and Cleaning Customers dimension..! ")

# Mapping the segments to match check constraint in customers entity

segment_map = {
    "Consumer" : "Retail",
    "Corporate" : "Wholesale",
    "Home Office" : "Online",
}

dataframe_raw["Cleaned_Segment"] = dataframe_raw["Segment"].map(segment_map) 

# Extracting Unique customers by removing duplicates customers based on the name

df_customers_raw = dataframe_raw[
    ["Customer Name", "Region", "Cleaned_Segment"]
].drop_duplicates(subset=["Customer Name"])

# Copying Extracted customers data to set columns names same as in the customer entity
df_Customers = df_customers_raw.copy()
df_Customers.columns = ["customer_name", "region", "segment"]


# Setting sequential IDs (indexes) to match MySQL AUTO_INCREMENT structure
df_Customers.index +=1
df_Customers.index.name = "customer_id" # giving name to index as same as name in customer entity
df_Customers = df_Customers.reset_index()

#-------------------------------------------------------------------
# Clean and Extract products dimension (column)
#----------------------------------------------------------------------

print(" Extracting and Calculating Products...! ")

# Derives the original unit price from Sales, Quantity, and Discount safely before deduplication.
# Formula used : Sales/ (Quantity * (1 - Discount)). Handles cases where discount is 100% (1.0)
dataframe_raw["Derived_Unit_Price"] = np.where(
    dataframe_raw["Discount"] == 1.0,
    dataframe_raw["Sales"] / dataframe_raw["Quantity"], 
    dataframe_raw["Sales"] / (dataframe_raw["Quantity"] * (1 - dataframe_raw["Discount"])), 
)


# Extracting unique product items by removing duplicates based on names
df_products_raw = dataframe_raw[
    ["Product Name", "Category", "Derived_Unit_Price"]
].copy()

# Groups by product name + category and takes the median price.

df_products_unique = ( 
    df_products_raw.groupby(["Product Name", "Category"])["Derived_Unit_Price"]
    .median()
    .reset_index()
)

# Copying Extracted Products data to set columns names same as in the products entity
df_Products = df_products_unique.copy()
df_Products.columns = ["product_name", "category", "unit_price"]
df_Products["unit_price"] = df_Products["unit_price"].round(2) # Rounding unit_price decimal points to 2 places for data consistency.

#Ensure no unit price violates Check(unit_price > 0)
df_Products.loc[df_Products["unit_price"] <= 0, "unit_price" ] = 1.00

# Setting sequential IDs (indexes) to match MySQL AUTO_INCREMENT structure
df_Products.index += 1
df_Products.index.name = "product_id"
df_Products = df_Products.reset_index()


#-------------------------------------------------------------------
# Building The Sales Fact Entity
#-------------------------------------------------------------------

print(" ...Processing Sales Transactions  (Entity) ...")

# Creating a working copy so we don’t modify the original raw data.
df_sales_build = dataframe_raw.copy()

# Transforming Date Data type from M/D/YYYY to YYYY-MM-DD
df_sales_build["sale_date"] = pd.to_datetime(
    df_sales_build["Order Date"]
).dt.strftime("%Y-%m-%d")

# Converts discount (eg..from decimal (0.2) to percentage (20.00)) to match  schema.
df_sales_build["discount_pct"] = (df_sales_build["Discount"] * 100).round(2)

# Entering payment methods from ENUM constraints randomly ...
payment_options = ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking"]
np.random.seed(42) # Maintain reproducibility across script execution
df_sales_build["payment_method"] = np.random.choice(
    payment_options, size= len(df_sales_build)
)

# Map Dimensions (columns) IDs back to the Facts Rows
df_sales_build = df_sales_build.merge(
    df_Customers[["customer_id", "customer_name"]],
    left_on="Customer Name",
    right_on="customer_name",
    how="left",
)

df_sales_build = df_sales_build.merge(
    df_Products[["product_id", "product_name", "unit_price"]],
    left_on="Product Name",
    right_on="product_name",
    how="left",
)

# Map Sales Reps based on matching region with territory
def assign_rep_region(region_name):
    available_rep = df_reps[df_reps["territory"] == region_name]["rep_id"].values
    if len(available_rep) == 0:
        available_rep = df_reps["rep_id"].values
    return np.random.choice(available_rep)

df_sales_build["rep_id"] = df_sales_build["Region"].apply(assign_rep_region)

# Filtering out only required target schema columns

df_sales_final = df_sales_build[
    [
        "sale_date",
        "product_id",
        "customer_id",
        "rep_id",
        "Quantity",
        "unit_price",
        "discount_pct",
        "payment_method",
    ]
].copy()


# Naming the columns as same as names in the sales entity...
df_sales_final.columns = [
    "sale_date",
    "product_id",
    "customer_id",
    "rep_id",
    "quantity",
    "unit_price",
    "discount",
    "payment_method",
]


# Setting sequential IDs (indexes) to match MySQL AUTO_INCREMENT structure
df_sales_final.index += 1
df_sales_final.index.name = "sale_id"
df_sales_final = df_sales_final.reset_index()


#-----------------------------------------------------------------------
# Now Saving everything as CSV files
#-----------------------------------------------------------------------

print(" ...Writing cleaned CSV files to target data folders...")

df_Products.to_csv(os.path.join(OUTPUT_DIRECTORY,"products.csv"), index=False)
df_Customers.to_csv(os.path.join(OUTPUT_DIRECTORY,"customers.csv"), index=False)
df_reps.to_csv(os.path.join(OUTPUT_DIRECTORY,"sales_reps.csv"), index=False)
df_sales_final.to_csv(os.path.join(OUTPUT_DIRECTORY,"sales.csv"), index=False)

print("|....Success ! All 4 files successfully created with appropriate data....| ")
print(f" --> {OUTPUT_DIRECTORY}products.csv ({len(df_Products)}) rows")
print(f" --> {OUTPUT_DIRECTORY}customers.csv ({len(df_Customers)}) rows")
print(f" --> {OUTPUT_DIRECTORY}sales_reps.csv ({len(df_reps)}) rows")
print(f" --> {OUTPUT_DIRECTORY}sales.csv ({len(df_sales_final)}) rows")

print(" -----Now we can place this data into database ------")



