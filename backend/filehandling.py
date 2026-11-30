import csv
from pathlib import Path

postal_patterns = {}

with (Path(__file__).with_name('PostCodes.csv')).open(
    newline='', encoding='utf-8'
) as f:
    reader = csv.DictReader(f)
    for row in reader:
        iso = row['ISO'].strip()
        regex = row['Regex'].strip()
        if regex:  
            postal_patterns[iso] = r'^' + regex + r'$'