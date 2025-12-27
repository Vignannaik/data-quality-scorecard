# Multi-Source Data Quality Scorecard

## 📋 Project Overview
This project assesses data quality across multiple sources (CSV files and MySQL database) and generates a comprehensive Excel scorecard with visual indicators showing completeness, accuracy, consistency, and uniqueness metrics.

## 🎯 Objective
Build a comprehensive scorecard that assesses data quality across multiple sources to identify data issues and measure overall data reliability.

## 🛠️ Technologies Used
- **Python 3.12**
- **pandas** - Data manipulation and analysis
- **SQLAlchemy** - Database connectivity
- **pymysql** - MySQL driver
- **openpyxl** - Excel file generation
- **MySQL 8.4** - Database management

## 📁 Project Structure
```
data_quality_scorecard/
├── data/
│   ├── source1_data.csv          # First CSV data source
│   └── source2_data.csv          # Second CSV data source
├── scripts/
│   ├── csv_profiler.py           # CSV data profiling module
│   ├── mysql_profiler.py         # MySQL data profiling module
│   ├── compare_sources.py        # Data comparison module
│   └── generate_scorecard.py     # Excel scorecard generator
├── output/
│   └── quality_scorecard.xlsx    # Final Excel scorecard
├── generate_data.py              # Sample data generator
└── README.md                     # Project documentation
```

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher

### Installation

1. **Clone or download the project**
```bash
cd Desktop
cd data_quality_scorecard
```

2. **Install required packages**
```bash
pip install pandas sqlalchemy pymysql openpyxl numpy
```

3. **Set up MySQL database**
```sql
CREATE DATABASE data_quality_test;
USE data_quality_test;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(15),
    age INT,
    registration_date DATE,
    city VARCHAR(50)
);
```

4. **Generate sample data (optional)**
```bash
python generate_data.py
```

## 📊 Quality Metrics Explained

### 1. Completeness (Weight: 25%)
**Definition:** Measures the percentage of non-null values across all fields.

**Formula:** 
```
Completeness = (Total cells - Null cells) / Total cells × 100
```

**Scoring:**
- 90-100%: Excellent (Green)
- 70-89%: Acceptable (Yellow)
- 0-69%: Needs Attention (Red)

---

### 2. Accuracy (Weight: 25%)
**Definition:** Validates whether data conforms to expected formats and ranges.

**Checks:**
- **Email Format:** Validates using regex pattern `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
- **Age Range:** Validates ages between 0-120 years

**Formula:**
```
Accuracy = Valid values / Total non-null values × 100
```

---

### 3. Consistency (Weight: 25%)
**Definition:** Measures data agreement across different sources for matching records.

**Formula:**
```
Consistency = (Total fields - Mismatched fields) / Total fields × 100
```

**Process:**
1. Identify common records using primary key (customer_id)
2. Compare each field value across sources
3. Count mismatches
4. Calculate consistency percentage

---

### 4. Uniqueness (Weight: 25%)
**Definition:** Detects duplicate records based on primary key.

**Formula:**
```
Uniqueness = (Total records - Duplicate records) / Total records × 100
Duplicate % = Duplicates / Total records × 100
```

---

### Overall Score Calculation
```
Overall Score = (Completeness + Accuracy + Consistency + Uniqueness) / 4
```

## 🎨 Color Coding System

| Score Range | Color | Status | Meaning |
|------------|-------|--------|---------|
| 90-100% | 🟢 Green | Excellent | Data quality is excellent, minimal issues |
| 70-89% | 🟡 Orange | Acceptable | Data quality is acceptable, some attention needed |
| 0-69% | 🔴 Red | Needs Attention | Data quality is poor, immediate action required |

## 💻 Usage

### Generate Complete Scorecard
```bash
cd scripts
python generate_scorecard.py
```

This will:
1. Profile both CSV files
2. Profile MySQL database
3. Compare data sources
4. Generate Excel scorecard in `output/` folder

### Profile Individual Sources
```bash
# Profile CSV files only
python csv_profiler.py

# Profile MySQL only
python mysql_profiler.py

# Compare CSV sources
python compare_sources.py
```

## 📈 Output

The generated Excel file (`quality_scorecard.xlsx`) contains:

1. **Executive Summary Sheet**
   - Overview of all data sources
   - Color-coded quality scores
   - Quick comparison view

2. **Detail Sheets** (one per source)
   - Total records and columns
   - Completeness score
   - Null analysis by column
   - Email validation results
   - Age validation results
   - Duplicate analysis

3. **Source Comparison Sheet**
   - Record distribution
   - Common vs unique records
   - Consistency score
   - Field-level mismatches

## 🔍 Data Quality Issues Detected

The system automatically detects:
- ✅ Missing values (nulls)
- ✅ Invalid email formats
- ✅ Age outliers (< 0 or > 120)
- ✅ Duplicate records
- ✅ Data inconsistencies across sources
- ✅ Format inconsistencies

## 📝 Scoring Logic Examples

### Example 1: Completeness
- Dataset with 1000 records × 7 columns = 7,000 total cells
- 150 null cells found
- Completeness = (7000 - 150) / 7000 × 100 = **97.86%** (Green ✅)

### Example 2: Email Accuracy
- 1000 email addresses
- 900 valid formats, 100 invalid formats
- Accuracy = 900 / 1000 × 100 = **90%** (Green ✅)

### Example 3: Consistency
- 850 common records between sources
- 850 records × 6 fields = 5,100 comparisons
- 5,024 mismatches found
- Consistency = (5100 - 5024) / 5100 × 100 = **1.49%** (Red ❌)

## 🛡️ Key Features

- ✅ Multi-source data profiling (CSV + MySQL)
- ✅ Automated quality metric calculation
- ✅ Visual color-coded indicators
- ✅ Detailed field-level analysis
- ✅ Cross-source data comparison
- ✅ Excel export with formatting
- ✅ Scalable to large datasets

## 📚 Tools & Resources Used

- **Python Documentation:** https://docs.python.org/
- **Pandas Documentation:** https://pandas.pydata.org/docs/
- **SQLAlchemy Documentation:** https://docs.sqlalchemy.org/
- **MySQL Documentation:** https://dev.mysql.com/doc/
- **OpenPyXL Documentation:** https://openpyxl.readthedocs.io/

## 👨‍💻 Author
Created for Data Analyst placement task assessment.

## 📄 License
This project is for educational and assessment purposes.

---

**For questions or issues, please refer to the code comments or documentation.**