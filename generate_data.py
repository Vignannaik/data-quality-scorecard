import random
import csv
from datetime import datetime, timedelta

# Configuration
NUM_RECORDS = 1000  # Change this to generate more/fewer records

# Sample data pools
first_names = ['Aarav', 'Vivaan', 'Aditya', 'Vihaan', 'Arjun', 'Sai', 'Arnav', 'Ayaan', 'Krishna', 'Ishaan',
               'Ananya', 'Diya', 'Aadhya', 'Saanvi', 'Kiara', 'Aaradhya', 'Kavya', 'Navya', 'Pari', 'Myra',
               'Raj', 'Rohan', 'Karan', 'Rahul', 'Amit', 'Priya', 'Sneha', 'Pooja', 'Neha', 'Riya']

last_names = ['Sharma', 'Verma', 'Patel', 'Kumar', 'Singh', 'Gupta', 'Reddy', 'Shah', 'Joshi', 'Nair',
              'Iyer', 'Menon', 'Rao', 'Desai', 'Mehta', 'Kapoor', 'Malhotra', 'Chopra', 'Bansal', 'Agarwal']

cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 'Ahmedabad', 
          'Jaipur', 'Lucknow', 'Chandigarh', 'Kochi', 'Indore', 'Bhopal', 'Nagpur']

email_domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'email.com']

def generate_phone():
    """Generate a 10-digit phone number"""
    return ''.join([str(random.randint(0, 9)) for _ in range(10)])

def generate_email(name, domain, add_error=False):
    """Generate email address"""
    clean_name = name.lower().replace(' ', '.')
    if add_error:
        # Introduce email format errors
        error_type = random.choice(['missing_at', 'missing_domain', 'invalid_char'])
        if error_type == 'missing_at':
            return f"{clean_name}{domain}"
        elif error_type == 'missing_domain':
            return f"{clean_name}@invalid"
        else:
            return f"{clean_name}@{domain.replace('.', '')}"
    return f"{clean_name}@{domain}"

def generate_date(start_year=2023, end_year=2024):
    """Generate a random date"""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    random_date = start + timedelta(days=random_days)
    
    # Sometimes use wrong format
    if random.random() < 0.05:  # 5% wrong format
        return random_date.strftime('%Y/%m/%d')
    return random_date.strftime('%Y-%m-%d')

def introduce_nulls(value, null_probability=0.03):
    """Randomly make values null"""
    return '' if random.random() < null_probability else value

def generate_source1_data(num_records):
    """Generate first CSV source with some data quality issues"""
    data = []
    
    for i in range(1, num_records + 1):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        full_name = f"{first_name} {last_name}"
        
        # Introduce some age outliers (5% chance)
        if random.random() < 0.05:
            age = random.choice([150, 200, -5, 0, 999])
        else:
            age = random.randint(18, 70)
        
        # Introduce email errors (10% chance)
        email = generate_email(full_name, random.choice(email_domains), 
                              add_error=(random.random() < 0.10))
        
        record = {
            'customer_id': i,
            'name': introduce_nulls(full_name, 0.03),
            'email': introduce_nulls(email, 0.02),
            'phone': introduce_nulls(generate_phone(), 0.02),
            'age': introduce_nulls(age, 0.03),
            'registration_date': introduce_nulls(generate_date(), 0.02),
            'city': introduce_nulls(random.choice(cities), 0.02)
        }
        
        data.append(record)
    
    return data

def generate_source2_data(num_records):
    """Generate second CSV source with different data quality issues"""
    data = []
    
    # Keep 70% same IDs as source1, add 30% new ones
    num_common = int(num_records * 0.7)
    
    for i in range(1, num_records + 1):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        full_name = f"{first_name} {last_name}"
        
        # For common IDs, introduce inconsistencies
        if i <= num_common:
            customer_id = i
            # 20% chance of data mismatch with source1
            if random.random() < 0.20:
                age = random.randint(18, 70)  # Different age
                email = generate_email(full_name, random.choice(email_domains))
            else:
                age = random.randint(18, 70)
                email = generate_email(full_name, random.choice(email_domains))
        else:
            customer_id = num_common + (i - num_common) * 2  # Different ID range
        
        # Less email errors in source2 (5% chance)
        email = generate_email(full_name, random.choice(email_domains), 
                              add_error=(random.random() < 0.05))
        
        # Normal age distribution
        age = random.randint(18, 70)
        
        record = {
            'customer_id': customer_id,
            'name': introduce_nulls(full_name, 0.02),
            'email': introduce_nulls(email, 0.01),
            'phone': introduce_nulls(generate_phone(), 0.01),
            'age': introduce_nulls(age, 0.02),
            'registration_date': introduce_nulls(generate_date(), 0.01),
            'city': introduce_nulls(random.choice(cities), 0.01)
        }
        
        data.append(record)
    
    # Add some duplicate records (2%)
    num_duplicates = int(num_records * 0.02)
    for _ in range(num_duplicates):
        data.append(random.choice(data[:num_common]).copy())
    
    return data

def save_to_csv(data, filename):
    """Save data to CSV file"""
    if not data:
        print(f"No data to save for {filename}")
        return
    
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    
    print(f"✅ Created {filename} with {len(data)} records")

# Generate data
print(f"Generating {NUM_RECORDS} records for each source...")
print("=" * 50)

source1_data = generate_source1_data(NUM_RECORDS)
source2_data = generate_source2_data(NUM_RECORDS)

# Save to CSV files
save_to_csv(source1_data, 'data/source1_data.csv')
save_to_csv(source2_data, 'data/source2_data.csv')

print("=" * 50)
print("✅ Data generation complete!")
print(f"\nData Quality Issues Introduced:")
print(f"  • Source 1: ~3% nulls, ~10% email errors, ~5% age outliers")
print(f"  • Source 2: ~2% nulls, ~5% email errors, ~2% duplicates")
print(f"  • ~20% data inconsistencies between sources")