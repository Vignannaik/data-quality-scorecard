import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from csv_profiler import DataProfiler
from mysql_profiler import MySQLProfiler
from compare_sources import DataComparator
import getpass

class ScorecardGenerator:
    """Generate comprehensive Excel scorecard with visual indicators"""
    
    def __init__(self, output_path):
        self.output_path = output_path
        self.workbook = Workbook()
        self.workbook.remove(self.workbook.active)  # Remove default sheet
    
    def get_color_for_score(self, score):
        """Return color based on score threshold"""
        if score >= 90:
            return "00C851"  # Green
        elif score >= 70:
            return "FFB300"  # Yellow/Orange
        else:
            return "FF4444"  # Red
    
    def apply_cell_style(self, cell, value, is_score=False, bold=False):
        """Apply consistent styling to cells"""
        cell.value = value
        cell.alignment = Alignment(horizontal='center', vertical='center')
        
        if bold:
            cell.font = Font(bold=True, size=11)
        
        if is_score and isinstance(value, (int, float)):
            color = self.get_color_for_score(value)
            cell.fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF", size=11)
    
    def create_summary_sheet(self, all_results):
        """Create executive summary dashboard"""
        ws = self.workbook.create_sheet("Executive Summary", 0)
        
        # Title
        ws.merge_cells('A1:H1')
        title_cell = ws['A1']
        title_cell.value = "Data Quality Scorecard - Executive Summary"
        title_cell.font = Font(bold=True, size=16, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="1F4788", end_color="1F4788", fill_type="solid")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 30
        
        # Headers
        headers = ['Source', 'Records', 'Completeness %', 'Email Accuracy %', 
                   'Age Accuracy %', 'Duplicates %', 'Overall Score']
        
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col_num)
            cell.value = header
            cell.font = Font(bold=True, size=11, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        
        # Data rows
        row = 4
        for result in all_results:
            ws.cell(row=row, column=1, value=result['source'])
            ws.cell(row=row, column=2, value=result['total_records'])
            
            completeness = result['completeness_score']
            email_acc = result['email_validation']['accuracy_percentage']
            age_acc = result['age_validation']['accuracy_percentage']
            dup_pct = result['duplicate_analysis']['duplicate_percentage']
            
            # Calculate overall score
            overall = round((completeness + email_acc + age_acc + (100 - dup_pct)) / 4, 2)
            
            self.apply_cell_style(ws.cell(row=row, column=3), completeness, is_score=True)
            self.apply_cell_style(ws.cell(row=row, column=4), email_acc, is_score=True)
            self.apply_cell_style(ws.cell(row=row, column=5), age_acc, is_score=True)
            self.apply_cell_style(ws.cell(row=row, column=6), dup_pct, is_score=True)
            self.apply_cell_style(ws.cell(row=row, column=7), overall, is_score=True)
            
            row += 1
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 20
        for col in ['B', 'C', 'D', 'E', 'F', 'G']:
            ws.column_dimensions[col].width = 18
        
        # Add legend
        legend_row = row + 2
        ws.merge_cells(f'A{legend_row}:G{legend_row}')
        legend_cell = ws[f'A{legend_row}']
        legend_cell.value = "Color Legend: 🟢 Green (90-100%) = Excellent  |  🟡 Orange (70-89%) = Acceptable  |  🔴 Red (0-69%) = Needs Attention"
        legend_cell.alignment = Alignment(horizontal='center')
        legend_cell.font = Font(italic=True, size=10)
    
    def create_detail_sheet(self, result):
        """Create detailed analysis sheet for each source"""
        ws = self.workbook.create_sheet(result['source'][:31])  # Excel sheet name limit
        
        # Title
        ws.merge_cells('A1:D1')
        title = ws['A1']
        title.value = f"Detailed Quality Report: {result['source']}"
        title.font = Font(bold=True, size=14, color="FFFFFF")
        title.fill = PatternFill(start_color="1F4788", end_color="1F4788", fill_type="solid")
        title.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        row = 3
        
        # Basic Statistics
        ws.merge_cells(f'A{row}:B{row}')
        ws[f'A{row}'] = "📊 Basic Statistics"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1
        
        stats = [
            ('Total Records', result['total_records']),
            ('Total Columns', result['total_columns']),
            ('Completeness Score', f"{result['completeness_score']}%")
        ]
        
        for label, value in stats:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1
        
        row += 1
        
        # Null Analysis
        ws.merge_cells(f'A{row}:B{row}')
        ws[f'A{row}'] = "🔍 Null Analysis by Column"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1
        
        ws[f'A{row}'] = "Column"
        ws[f'B{row}'] = "Null %"
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'].font = Font(bold=True)
        row += 1
        
        for col, null_pct in result['null_analysis'].items():
            ws[f'A{row}'] = col
            cell = ws[f'B{row}']
            self.apply_cell_style(cell, f"{null_pct}%", is_score=(null_pct < 5))
            row += 1
        
        row += 1
        
        # Email Validation
        ws.merge_cells(f'A{row}:B{row}')
        ws[f'A{row}'] = "📧 Email Validation"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1
        
        email_data = [
            ('Valid Emails', result['email_validation']['valid']),
            ('Invalid Emails', result['email_validation']['invalid']),
            ('Accuracy %', f"{result['email_validation']['accuracy_percentage']}%")
        ]
        
        for label, value in email_data:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            if 'Accuracy' in label:
                self.apply_cell_style(ws[f'B{row}'], value, 
                                    is_score=True if isinstance(value, str) and '%' in value else False)
            row += 1
        
        row += 1
        
        # Age Validation
        ws.merge_cells(f'A{row}:B{row}')
        ws[f'A{row}'] = "🎂 Age Validation"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1
        
        age_data = [
            ('Valid Ages', result['age_validation']['valid']),
            ('Invalid Ages', result['age_validation']['invalid']),
            ('Accuracy %', f"{result['age_validation']['accuracy_percentage']}%")
        ]
        
        for label, value in age_data:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            if 'Accuracy' in label:
                self.apply_cell_style(ws[f'B{row}'], value, is_score=True)
            row += 1
        
        row += 1
        
        # Duplicate Analysis
        ws.merge_cells(f'A{row}:B{row}')
        ws[f'A{row}'] = "🔄 Duplicate Analysis"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        row += 1
        
        dup_data = [
            ('Duplicate Records', result['duplicate_analysis']['duplicates']),
            ('Unique Records', result['duplicate_analysis']['unique']),
            ('Duplicate %', f"{result['duplicate_analysis']['duplicate_percentage']}%")
        ]
        
        for label, value in dup_data:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 20
    
    def create_comparison_sheet(self, comparison_results):
        """Create data source comparison sheet"""
        ws = self.workbook.create_sheet("Source Comparison")
        
        # Title
        ws.merge_cells('A1:D1')
        title = ws['A1']
        title.value = "Data Source Comparison Analysis"
        title.font = Font(bold=True, size=14, color="FFFFFF")
        title.fill = PatternFill(start_color="1F4788", end_color="1F4788", fill_type="solid")
        title.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        row = 3
        
        # Comparison Summary
        ws[f'A{row}'] = "Metric"
        ws[f'B{row}'] = "Value"
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'].font = Font(bold=True)
        row += 1
        
        metrics = [
            (f"{comparison_results['source1_name']} Records", comparison_results['source1_total']),
            (f"{comparison_results['source2_name']} Records", comparison_results['source2_total']),
            ("Common Records", comparison_results['common_records']),
            (f"Only in {comparison_results['source1_name']}", comparison_results['unique_to_source1']),
            (f"Only in {comparison_results['source2_name']}", comparison_results['unique_to_source2']),
            ("Consistency Score", f"{comparison_results['consistency_score']}%")
        ]
        
        for label, value in metrics:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            if 'Consistency' in label:
                self.apply_cell_style(ws[f'B{row}'], comparison_results['consistency_score'], is_score=True)
            row += 1
        
        row += 2
        
        # Mismatches by column
        if comparison_results['mismatches']['mismatches_by_column']:
            ws[f'A{row}'] = "Column"
            ws[f'B{row}'] = "Mismatches"
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'B{row}'].font = Font(bold=True)
            row += 1
            
            for col, count in comparison_results['mismatches']['mismatches_by_column'].items():
                ws[f'A{row}'] = col
                ws[f'B{row}'] = count
                row += 1
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
    
    def generate(self, csv1_path, csv2_path, mysql_config=None):
        """Generate complete scorecard"""
        print("\n" + "="*70)
        print("Generating Data Quality Scorecard...")
        print("="*70)
        
        all_results = []
        
        # Profile CSV Source 1
        print("\n📊 Profiling CSV Source 1...")
        df1 = pd.read_csv(csv1_path)
        profiler1 = DataProfiler(df1, 'CSV_Source_1')
        results1 = profiler1.profile()
        all_results.append(results1)
        print(f"✅ CSV Source 1: {results1['total_records']} records analyzed")
        
        # Profile CSV Source 2
        print("\n📊 Profiling CSV Source 2...")
        df2 = pd.read_csv(csv2_path)
        profiler2 = DataProfiler(df2, 'CSV_Source_2')
        results2 = profiler2.profile()
        all_results.append(results2)
        print(f"✅ CSV Source 2: {results2['total_records']} records analyzed")
        
        # Profile MySQL (if config provided)
        if mysql_config:
            print("\n📊 Profiling MySQL Database...")
            mysql_profiler = MySQLProfiler(**mysql_config)
            results_mysql = mysql_profiler.profile()
            if results_mysql:
                all_results.append(results_mysql)
                print(f"✅ MySQL: {results_mysql['total_records']} records analyzed")
        
        # Compare CSV sources
        print("\n🔍 Comparing data sources...")
        comparator = DataComparator(df1, df2, 'CSV_Source_1', 'CSV_Source_2')
        comparison_results = comparator.compare()
        print(f"✅ Comparison complete: {comparison_results['consistency_score']}% consistency")
        
        # Generate Excel sheets
        print("\n📝 Creating Excel scorecard...")
        self.create_summary_sheet(all_results)
        print("✅ Executive Summary created")
        
        for result in all_results:
            self.create_detail_sheet(result)
            print(f"✅ Detail sheet created for {result['source']}")
        
        self.create_comparison_sheet(comparison_results)
        print("✅ Comparison sheet created")
        
        # Save workbook
        self.workbook.save(self.output_path)
        print("\n" + "="*70)
        print(f"🎉 Scorecard generated successfully!")
        print(f"📁 Location: {self.output_path}")
        print("="*70 + "\n")


# Main execution
if __name__ == "__main__":
    print("\n" + "="*70)
    print("Data Quality Scorecard Generator")
    print("="*70)
    
    # Get MySQL password
    print("\nTo include MySQL data in the scorecard, enter your MySQL password.")
    print("(Press Enter to skip MySQL and only analyze CSV files)")
    mysql_password = getpass.getpass("MySQL root password (or press Enter to skip): ")
    
    mysql_config = None
    if mysql_password:
        mysql_config = {
            'host': 'localhost',
            'user': 'root',
            'password': mysql_password,
            'database': 'data_quality_test',
            'table_name': 'customers'
        }
    
    # Generate scorecard
    generator = ScorecardGenerator('../output/quality_scorecard.xlsx')
    generator.generate(
        csv1_path='../data/source1_data.csv',
        csv2_path='../data/source2_data.csv',
        mysql_config=mysql_config
    )