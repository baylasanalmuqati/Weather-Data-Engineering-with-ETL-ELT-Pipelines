import pandas as pd
import requests
import sqlite3

# Define file paths 
CSV_FILE_PATH = "C:/Users/sarab/venv/london_weather.csv"  # Path to the provided weather CSV file
API_URL = "http://api.weatherapi.com/v1/current.json?key=dbd4802920174b0abd884925252404&q=London&aqi=no"
#database
DB_PATH = "C:/Users/sarab/OneDrive/سطح المكتب/sqlite-tools-win32-x86-3430200/deproject.db"  # SQLite database path

# Function to extract data from CSV
def extract_csv(file_path):
    try:
        df = pd.read_csv(file_path)
        df.columns = df.columns.str.lower()  # Convert column names to lowercase
        df['symbol'] = 'London'  # Add a symbol column to match with the API data
        df['date'] = pd.to_datetime(df['date'], errors='coerce')  # Convert to datetime, invalid dates will be NaT
        df['date'] = df['date'].fillna('Unknown')  # Replace NaT with 'Unknown' or any placeholder
        print("CSV Data Extracted Successfully")
        return df
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        return pd.DataFrame()

# Function to extract data from the weather API
def extract_api(api_url):
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        api_data = response.json()

        # Extract relevant data from the API response
        if "current" in api_data:
            weather_data = api_data['current']
            api_df = pd.DataFrame([weather_data])

            # Extracting specific weather data to columns
            api_df['symbol'] = 'London'  # Adding the city name as the symbol
            api_df['temperature'] = api_df['temp_c']
            api_df['humidity'] = api_df['humidity']
            api_df['pressure'] = api_df['pressure_mb']
            api_df['wind_speed'] = api_df['wind_kph']
            api_df['condition'] = api_df['condition'].apply(lambda x: x['text'])  # Weather condition
            api_df['wind_direction'] = api_df['wind_dir']
            api_df['precipitation'] = api_df['precip_mm']
            api_df['timestamp'] = pd.to_datetime(api_data['location']['localtime'])  # Local time in London

            # Drop unneeded columns and adjust column names
            api_df = api_df[['symbol', 'temperature', 'humidity', 'pressure', 'wind_speed', 'condition', 'wind_direction', 'precipitation', 'timestamp']]

            print("Weather API Data Extracted Successfully")
            return api_df
        else:
            print("Error: No 'current' data found in API response.")
            return pd.DataFrame()

    except Exception as e:
        print(f"Error fetching data from API: {e}")
        return pd.DataFrame()

# Function to clean and merge the data
def clean_data(csv_df, api_df):
    if csv_df.empty or api_df.empty:
        print("No data to clean!")
        return pd.DataFrame()

    print("Before Cleaning:")
    print("CSV Columns:", csv_df.columns.tolist())
    print("API Columns:", api_df.columns.tolist())

    # Now we merge based on the constant value 'symbol' (London)
    # We don't rely on 'date' anymore because we are adding the same weather data for all CSV rows
    merged_df = pd.merge(csv_df, api_df, how='left', on='symbol')

    # Handle missing values
    merged_df.fillna({"temperature": "Unknown", "humidity": "Unknown", "pressure": "Unknown", "wind_speed": "Unknown",
                      "condition": "Unknown", "wind_direction": "Unknown", "precipitation": "Unknown"}, inplace=True)

    print("Data Successfully Cleaned and Merged")
    return merged_df

# Function to store data into SQLite database
def store_data_to_db(df, db_path):
    try:
        conn = sqlite3.connect(db_path)
        df.to_sql('merged_weather_data', conn, if_exists='replace', index=False)
        conn.close()
        print("Data successfully stored into the SQLite database.")
    except Exception as e:
        print(f"Error storing data to database: {e}")

# Main ETL process
def main():
    print("Starting ETL process...")

    # Extract data from CSV and API
    csv_data = extract_csv(CSV_FILE_PATH)
    api_data = extract_api(API_URL)

    # Clean and merge the data
    cleaned_data = clean_data(csv_data, api_data)

    if not cleaned_data.empty:
        print("ETL process completed successfully!")
        print(cleaned_data.head())  # Display a sample of the merged data
        
        # Store the cleaned data into SQLite database
        store_data_to_db(cleaned_data, DB_PATH)
    else:
        print("ETL process failed: No data to process.")

if __name__ == "__main__":
    main()