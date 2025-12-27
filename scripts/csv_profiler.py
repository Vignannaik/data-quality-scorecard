import pandas as pd
import re

class DataProfiler:
    """Profile data quality for any dataset"""
    
    def __init__(self, df, source_name):
        self.df = df
        self.source_name = source_name
        self.results = {}
    
    def check_nulls(self):
        """Calculate null percentage for each column"""
        total_rows = len(self.df)
        null_counts = self.df.isnull().sum()
        null_percentages = (null_counts / total_rows * 100).round(2)
        return null_percentages.to_dict()
    
    def check_email_format(self, column='email'):
        """Validate email format using regex"""
        if column not in self.df.columns:
            return {'valid': 0, 'invalid': 0, 'accuracy_percentage': 0}
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        valid_count = self.df[column].apply(
            lambda x: bool(re.match(email_pattern, str(x))) if pd.notna(x) else False
        ).sum()
        total_non_null = self.df[column].notna().sum()
        
        return {
            'valid': int(valid_count),
            'invalid': int(total_non_null - valid_count),
            'accuracy_percentage': round(valid_count / total_non_null * 100, 2) if total_non_null > 0 else 0
        }
    
    def check_age_range(self, column='age', min_age=0, max_age=120):
        """Check if age values are within valid range"""
        if column not in self.df.columns:
            return {'valid': 0, 'invalid': 0, 'accuracy_percentage': 0}
        
        valid_count = self.df[column].apply(
            lambda x: min_age <= x <= max_age if pd.notna(x) else False
        ).sum()
        total_non_null = self.df[column].notna().sum()
        
        return {
            'valid': int(valid_count),
            'invalid': int(total_non_null - valid_count),
            'accuracy_percentage': round(valid_count / total_non_null * 100, 2) if total_non_null > 0 else 0
        }
    
    def check_duplicates(self, column='customer_id'):
        """Check for duplicate records based on key column"""
        if column not in self.df.columns:
            return {'duplicates': 0, 'unique': 0, 'duplicate_percentage': 0}
        
        total = len(self.df)
        unique = self.df[column].nunique()
        duplicates = total - unique
        
        return {
            'duplicates': int(duplicates),
            'unique': int(unique),
            'duplicate_percentage': round(duplicates / total * 100, 2) if total > 0 else 0
        }
    
    def calculate_completeness(self):
        """Calculate overall completeness score"""
        total_cells = self.df.size
        non_null_cells = total_cells - self.df.isnull().sum().sum()
        completeness = round(non_null_cells / total_cells * 100, 2)
        return completeness
    
    def profile(self):
        """Run all profiling checks and return results"""
        self.results = {
            'source': self.source_name,
            'total_records': len(self.df),
            'total_columns': len(self.df.columns),
            'completeness_score': self.calculate_completeness(),
            'null_analysis': self.check_nulls(),
            'email_validation': self.check_email_format(),
            'age_validation': self.check_age_range(),
            'duplicate_analysis': self.check_duplicates()
        }
        return self.results
    
    def print_summary(self):
        """Print a formatted summary of results"""
        if not self.results:
            self.profile()
        
        print(f"\n{'='*60}")
        print(f"Data Quality Report: {self.results['source']}")
        print(f"{'='*60}")
        print(f"Total Records: {self.results['total_records']}")
        print(f"Total Columns: {self.results['total_columns']}")
        print(f"Completeness Score: {self.results['completeness_score']}%")
        print(f"\nEmail Accuracy: {self.results['email_validation']['accuracy_percentage']}%")
        print(f"  Valid: {self.results['email_validation']['valid']}")
        print(f"  Invalid: {self.results['email_validation']['invalid']}")
        print(f"\nAge Accuracy: {self.results['age_validation']['accuracy_percentage']}%")
        print(f"  Valid: {self.results['age_validation']['valid']}")
        print(f"  Invalid: {self.results['age_validation']['invalid']}")
        print(f"\nDuplicate Analysis:")
        print(f"  Duplicates: {self.results['duplicate_analysis']['duplicates']} ({self.results['duplicate_analysis']['duplicate_percentage']}%)")
        print(f"  Unique: {self.results['duplicate_analysis']['unique']}")
        print(f"{'='*60}\n")


# Test the profiler
if __name__ == "__main__":
    print("Testing CSV Profiler...")
    
    # Profile Source 1
    df1 = pd.read_csv('../data/source1_data.csv')
    profiler1 = DataProfiler(df1, 'CSV_Source_1')
    results1 = profiler1.profile()
    profiler1.print_summary()
    
    # Profile Source 2
    df2 = pd.read_csv('../data/source2_data.csv')
    profiler2 = DataProfiler(df2, 'CSV_Source_2')
    results2 = profiler2.profile()
    profiler2.print_summary()