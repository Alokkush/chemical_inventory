#!/usr/bin/env python3
"""
Import check-in records from closing stock CSV for March 31, 2026
Matches chemical names and uses Closing Stock values as check-in quantities
All vendors will be set to "shop floor"
"""
import csv
import sqlite3
import re
from pathlib import Path

db_path = Path(__file__).parent / "chemical_inventory.db"
csv_path = Path(__file__).parent / "chemical_stock_31_3_2026-1.csv"

def normalize_name(name):
    """Normalize chemical name for better matching"""
    name = name.strip().lower()
    name = re.sub(r'[\(\)]', '', name)
    name = re.sub(r'\s+', ' ', name)
    return name

def find_chemical_match(cursor, csv_name):
    """Find matching chemical in database using manual mapping and fuzzy matching"""
    
    normalized_csv = normalize_name(csv_name)
    
    # Manual mapping for known name differences
    manual_mapping = {
        'attach ultralow 2200 carrier': 'Ultralux 2200 Carrier',
        'attach ultralow 2200 booster': 'Ultralux 2200 Booster',
        'atotech ultralow modifier': 'Ultralux 2200 Modifier',
        'atotech ultralux 3100 makeup': 'ULTRAUX 3100 MAKEUP',
        'zinc dust': 'Grow Clear ZD (ZincDust)',
        'corrgurd pf 3049-blk top': 'Corrogard 3049 Pf',
        'corrgurd pf 3049-additive k': 'CORROGARD-3049PF-ADDITIVE',
        'growel blk 791': 'CRROWCHROME-ZN BLK-791',
        'zni2085 base': 'ZINCALLOY 2085 BASE',
        'zni 2085 brightner': 'ZINCALLOY ZNI 2085 BRIGHTENER',
        'zni 2085 add.k': 'ZINCALLOY ZNI 2085 ADDITIVE K',
        'caustic soda naoh': 'Caustic Soda(NaOH)',
        'koh': 'Caustic Soda(KOH)',
        'atotech reflectalloy zna 95 brightner': 'Reflectalloy ZNA 95 Brightener 3x',
        'atotech reflectalloy zna 97 brightner': 'Reflectalloy ZNA 97 Brightener',
        'castrol oil-902': 'Castrol Oil 902',
        'cov. nickel 285 base': 'Performa 285 Base',
        'add.k 285': 'Performa 285 Additive.K',
        'add.lcd': 'Performa Additive 285 LCD',
        'bri-unuirsal 285': 'Performa 285 Brightener Universal',
        'finin.gaurd-460': 'Finigard 460',
        'finidip-selver': 'Finidip Silver Zn.Ni',
        'bas fe 260 iron covi': 'Performa 260 Fe',
        'base rack 260': 'Performa 260 Base Rack',
        'stabilizar 260': 'Performa 260 Stabilizer',
        'brightner 260': 'Performa 260 Brightener',
        'dip.ft 190': 'Post Dip FT 190',
        'blk 727': 'Lanthane Black 727',
        'presol 1800': 'Presolex 1800',
        'presol 1801': 'Presolex 1801',
        'purifaier01-alk line': 'Envirozin 240 Purifier 01',
        'purifaier02': 'Envirozin 240 Purifier 02',
        'base 240': 'Envirozin 240 Base',
        'brightner 240': 'Envirozin 240 Brightener',
        'yellow 3180': 'Lanthane 3180 Tr. Yellow',
        'fingar200a': 'Finigard 200A',
        'black 728.2': 'Finidip 728.2 Black',
        'bass 288-zinc nickel': 'PERFORMA 288 BASE',
        'ni-cp l 288': 'PERFORMA 288 NICPL',
        'brightner 288': 'PERFORMA 288 BRIGHTENER',
        'purifier 288': 'PERFORMA 288 PURIFIER',
    }
    
    # Check manual mapping first
    if normalized_csv in manual_mapping:
        db_name = manual_mapping[normalized_csv]
        cursor.execute("SELECT sku, name, unit FROM chemicals WHERE name = ?", (db_name,))
        result = cursor.fetchone()
        if result:
            return result
    
    # Fallback: Try direct match
    cursor.execute("SELECT sku, name, unit FROM chemicals")
    all_chemicals = cursor.fetchall()
    
    for sku, db_name, unit in all_chemicals:
        normalized_db = normalize_name(db_name)
        if normalized_csv == normalized_db:
            return sku, db_name, unit
    
    return None

def import_checkins_from_closing_stock():
    """Import check-in records from closing stock CSV"""
    
    if not csv_path.exists():
        print(f"❌ Error: CSV file not found at {csv_path}")
        return False
    
    if not db_path.exists():
        print(f"❌ Error: Database not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        print("=" * 80)
        print("IMPORT CHECK-IN RECORDS FROM CLOSING STOCK - MARCH 31, 2026")
        print("=" * 80)
        print(f"\nTotal records in CSV: {len(rows)}")
        print(f"Vendor for all records: shop floor")
        print(f"Check-in Date: 2026-03-31")
        print("-" * 80)
        
        success_count = 0
        error_count = 0
        skipped_count = 0
        not_found_count = 0
        
        checkin_date = "2026-03-31"
        checkin_timestamp = f"{checkin_date}T00:00:00"
        vendor = "shop floor"
        
        for idx, row in enumerate(rows, 1):
            csv_name = row.get('Chemical Name', '').strip()
            
            if not csv_name:
                continue
            
            try:
                closing_stock = float(row.get('Closing Stock', '0').strip())
            except ValueError:
                print(f"  [{idx}/{len(rows)}] ❌ Invalid closing stock for '{csv_name}'")
                error_count += 1
                continue
            
            if closing_stock == 0:
                print(f"  [{idx}/{len(rows)}] ⚠️  SKIPPED: Zero closing stock for '{csv_name}'")
                skipped_count += 1
                continue
            
            match = find_chemical_match(cursor, csv_name)
            
            if not match:
                print(f"  [{idx}/{len(rows)}] ❌ NOT FOUND: '{csv_name}' (Stock: {closing_stock})")
                not_found_count += 1
                continue
            
            sku, db_name, unit = match
            no_of_cans = 1
            can_quantity = closing_stock
            total_quantity = can_quantity * no_of_cans
            
            try:
                cursor.execute("""
                    INSERT INTO checkins 
                    (sku, name, bill_no, vendor, can_quantity, no_of_cans, total_quantity, 
                     unit, batch_no, expiry_date, remark, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    sku,
                    db_name,
                    '',
                    vendor,
                    can_quantity,
                    no_of_cans,
                    total_quantity,
                    unit if unit and unit != 'None' else '',
                    f'BATCH-{checkin_date}',
                    '',
                    f'Opening stock from closing stock report - {checkin_date}',
                    checkin_timestamp
                ))
                
                success_count += 1
                print(f"  [{idx}/{len(rows)}] ✅ {db_name:50s} | Stock: {closing_stock:8.2f} {unit:10s}")
                
            except Exception as e:
                print(f"  [{idx}/{len(rows)}] ❌ ERROR inserting '{db_name}': {str(e)}")
                error_count += 1
        
        conn.commit()
        
        print("\n" + "=" * 80)
        print("IMPORT SUMMARY")
        print("=" * 80)
        print(f"  Total Records in CSV:     {len(rows)}")
        print(f"  Successfully Imported:    {success_count}")
        print(f"  Skipped (0 stock):        {skipped_count}")
        print(f"  Not Found in Database:    {not_found_count}")
        print(f"  Errors:                   {error_count}")
        print("=" * 80)
        
        if success_count > 0:
            print(f"\n✅ Import completed successfully!")
            print(f"   {success_count} check-in records added for {checkin_date}")
            print(f"   All records have vendor = 'shop floor'")
        else:
            print(f"\n⚠️  No records were imported.")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\nThis script will import check-in records from closing stock CSV:")
    print(f"  CSV File: {csv_path.name}")
    print(f"  Date: 2026-03-31")
    print(f"  Vendor: shop floor")
    print(f"  Quantity Source: Closing Stock column")
    print("\nNote: Only chemicals with closing stock > 0 will be imported.\n")
    
    response = input("Do you want to proceed? (yes/no): ")
    
    if response.lower() == 'yes':
        import_checkins_from_closing_stock()
    else:
        print("\n❌ Import cancelled by user.")
