import pandas as pd
from sqlalchemy import create_engine
from csv_profiler import DataProfiler
import urllib.parse

class MySQLProfiler:
    """Profile data quality from MySQL database"""
    
    def __init__(self, host, user, password, database, table_name):
        # Properly encode password to handle special characters
        encoded_password = urllib.parse.quote_plus(password)
        self.connection_string = f'mysql+pymysql://{user}:{encoded_password}@{host}:3306/{database}'
        self.engine = None
        self.table_name = table_name
        self.df = None
    
    def connect(self):
        """Establish connection to MySQL"""
        try:
            self.engine = create_engine(self.connection_string)
            # Test connection
            with self.engine.connect() as conn:
                print(f"✅ Successfully connected to MySQL database")
            return True
        except Exception as e:
            print(f"❌ Error connecting to MySQL: {e}")
            return False
    
    def fetch_data(self):
        """Fetch data from MySQL table"""
        try:
            if self.engine is None:
                if not self.connect():
                    return None
            
            query = f"SELECT * FROM {self.table_name}"
            self.df = pd.read_sql(query, self.engine)
            print(f"✅ Successfully fetched {len(self.df)} records from MySQL table '{self.table_name}'")
            return self.df
        except Exception as e:
            print(f"❌ Error fetching data from MySQL: {e}")
            return None
    
    def profile(self):
        """Profile MySQL data using DataProfiler"""
        if self.df is None:
            self.fetch_data()
        
        if self.df is not None:
            profiler = DataProfiler(self.df, f'MySQL_{self.table_name}')
            return profiler.profile()
        return None


# Test the MySQL profiler
if __name__ == "__main__":
    print("Testing MySQL Profiler...")
    print("="*60)
    
    # Get MySQL password from user
    import getpass
    password = getpass.getpass("Enter your MySQL root password: ")
    
    # Create MySQL profiler
    mysql_profiler = MySQLProfiler(
        host='localhost',
        user='root',
        password=password,
        database='data_quality_test',
        table_name='customers'
    )
    
    # Fetch and profile data
    results = mysql_profiler.profile()
    
    if results:
        # Print formatted summary
        profiler = DataProfiler(mysql_profiler.df, results['source'])
        profiler.results = results
        profiler.print_summary()