import pandas as pd

class DataComparator:
    """Compare data quality and consistency between two data sources"""
    
    def __init__(self, df1, df2, source1_name, source2_name, key_column='customer_id'):
        self.df1 = df1
        self.df2 = df2
        self.source1_name = source1_name
        self.source2_name = source2_name
        self.key_column = key_column
    
    def find_common_records(self):
        """Find records present in both sources"""
        # Get unique IDs from each source
        ids1 = set(self.df1[self.key_column].dropna().unique())
        ids2 = set(self.df2[self.key_column].dropna().unique())
        common_ids = ids1 & ids2
        return len(common_ids), common_ids
    
    def find_unique_records(self):
        """Find records unique to each source"""
        ids1 = set(self.df1[self.key_column].dropna().unique())
        ids2 = set(self.df2[self.key_column].dropna().unique())
        
        only_in_source1 = ids1 - ids2
        only_in_source2 = ids2 - ids1
        
        return {
            'only_in_source1': len(only_in_source1),
            'only_in_source2': len(only_in_source2),
            'source1_ids': only_in_source1,
            'source2_ids': only_in_source2
        }
    
    def find_mismatches(self):
        """Find data inconsistencies between sources for common records"""
        common_count, common_ids = self.find_common_records()
        
        if common_count == 0:
            return {
                'mismatches_by_column': {},
                'total_mismatches': 0,
                'mismatch_examples': []
            }
        
        # Remove duplicates before comparison (keep first occurrence)
        df1_dedup = self.df1.drop_duplicates(subset=[self.key_column], keep='first')
        df2_dedup = self.df2.drop_duplicates(subset=[self.key_column], keep='first')
        
        # Filter to common records only
        df1_common = df1_dedup[df1_dedup[self.key_column].isin(common_ids)].copy()
        df2_common = df2_dedup[df2_dedup[self.key_column].isin(common_ids)].copy()
        
        # Create dictionaries for comparison
        df1_dict = df1_common.set_index(self.key_column).to_dict('index')
        df2_dict = df2_common.set_index(self.key_column).to_dict('index')
        
        mismatches = {}
        mismatch_details = []
        
        for cid in sorted(common_ids):
            if cid in df1_dict and cid in df2_dict:
                row1 = df1_dict[cid]
                row2 = df2_dict[cid]
                
                for col in row1.keys():
                    if col in row2 and col != self.key_column:
                        val1 = row1[col]
                        val2 = row2[col]
                        
                        # Check if values are different (handle NaN properly)
                        is_different = False
                        if pd.isna(val1) and pd.isna(val2):
                            is_different = False
                        elif pd.isna(val1) or pd.isna(val2):
                            is_different = True
                        else:
                            is_different = (str(val1) != str(val2))
                        
                        if is_different:
                            if col not in mismatches:
                                mismatches[col] = 0
                            mismatches[col] += 1
                            
                            # Store first 5 examples per column
                            if len([m for m in mismatch_details if m['column'] == col]) < 2:
                                mismatch_details.append({
                                    'customer_id': cid,
                                    'column': col,
                                    'source1_value': val1,
                                    'source2_value': val2
                                })
        
        return {
            'mismatches_by_column': mismatches,
            'total_mismatches': sum(mismatches.values()),
            'mismatch_examples': mismatch_details[:10]  # Limit to 10 examples
        }
    
    def calculate_consistency_score(self):
        """Calculate consistency percentage between sources"""
        common_count, common_ids = self.find_common_records()
        
        if common_count == 0:
            return 0
        
        mismatches = self.find_mismatches()
        
        # Calculate total possible comparisons
        common_columns = set(self.df1.columns) & set(self.df2.columns)
        common_columns.discard(self.key_column)
        
        total_comparisons = common_count * len(common_columns)
        total_mismatches = mismatches.get('total_mismatches', 0)
        
        consistency = round((1 - total_mismatches / total_comparisons) * 100, 2) if total_comparisons > 0 else 0
        return consistency
    
    def compare(self):
        """Run complete comparison analysis"""
        common_count, common_ids = self.find_common_records()
        unique_records = self.find_unique_records()
        mismatches = self.find_mismatches()
        consistency_score = self.calculate_consistency_score()
        
        results = {
            'source1_name': self.source1_name,
            'source2_name': self.source2_name,
            'source1_total': len(self.df1),
            'source2_total': len(self.df2),
            'common_records': common_count,
            'unique_to_source1': unique_records['only_in_source1'],
            'unique_to_source2': unique_records['only_in_source2'],
            'consistency_score': consistency_score,
            'mismatches': mismatches
        }
        
        return results
    
    def print_comparison_report(self):
        """Print formatted comparison report"""
        results = self.compare()
        
        print(f"\n{'='*70}")
        print(f"Data Comparison Report")
        print(f"{results['source1_name']} vs {results['source2_name']}")
        print(f"{'='*70}")
        print(f"\nRecord Distribution:")
        print(f"  {results['source1_name']}: {results['source1_total']} records")
        print(f"  {results['source2_name']}: {results['source2_total']} records")
        print(f"  Common records: {results['common_records']}")
        print(f"  Only in {results['source1_name']}: {results['unique_to_source1']}")
        print(f"  Only in {results['source2_name']}: {results['unique_to_source2']}")
        
        print(f"\n🎯 Consistency Score: {results['consistency_score']}%")
        
        if results['mismatches'].get('mismatches_by_column'):
            print(f"\nData Mismatches by Column:")
            for col, count in results['mismatches']['mismatches_by_column'].items():
                print(f"  • {col}: {count} mismatches")
            
            if results['mismatches'].get('mismatch_examples'):
                print(f"\nExample Mismatches:")
                for example in results['mismatches']['mismatch_examples']:
                    print(f"  ID {example['customer_id']} - {example['column']}:")
                    print(f"    {results['source1_name']}: {example['source1_value']}")
                    print(f"    {results['source2_name']}: {example['source2_value']}")
        else:
            print(f"\n✅ No data mismatches found for common records!")
        
        print(f"{'='*70}\n")
        
        return results


# Test the comparator
if __name__ == "__main__":
    print("Testing Data Comparator...")
    
    # Load CSV sources
    df1 = pd.read_csv('../data/source1_data.csv')
    df2 = pd.read_csv('../data/source2_data.csv')
    
    # Compare sources
    comparator = DataComparator(df1, df2, 'CSV_Source_1', 'CSV_Source_2')
    results = comparator.print_comparison_report()