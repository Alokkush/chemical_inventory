#!/usr/bin/env python3
"""
Import check-in records from CSV file for March 31, 2026
This script reads the CSV and creates check-in records in the database
"""
import csv
import sqlite3
from pathlib import Path
from datetime import datetime

db_path = Path(__file__).parent / "chemical_inventory.db"
csv_path = Path(__file__).parent / "chemicals_checkin_2026-03-31.csv"

def import_checkins():
    """Import check-in records from CSV"""
    
    if not csv_path.exists():
        print(f"❌ Error: CSV file not found at {csv_path}")
        return False
    
    if not db_path.exists():
        print(f"❌ Error: Database not found at {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Read CSV file
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        print("=" * 70)
        print("IMPORT CHECK-IN RECORDS - MARCH 31, 2026")
        print("=" * 70)
        print(f"\nTotal records in CSV: {len(rows)}")
        
        success_count = 0
        error_count = 0
        skipped_count = 0
        
        checkin_date = "2026-03-31"
        checkin_timestamp = f"{checkin_date}T00:00:00"
        
        print(f"\nCheck-in Date: {checkin_date}")
        print("-" * 70)
        
        for idx, row in enumerate(rows, 1):
            sku = row.get('SKU', '').strip()
            name = row.get('Chemical Name', '').strip()
            unit = row.get('Unit', '').strip()
            
            try:
                can_quantity = float(row.get('Check-in Quantity', '0').strip())
                no_of_cans = int(row.get('No of Cans', '1').strip())
            except ValueError:
                print(f"  [{idx}/{len(rows)}] ❌ Invalid quantity for {sku}: {row.get('Check-in Quantity')}")
                error_count += 1
                continue
            
            supplier = row.get('Supplier', 'Default Supplier').strip()
            batch_no = row.get('Batch No', '').strip()
            remark = row.get('Remark', '').strip()
            
            total_quantity = can_quantity * no_of_cans
            
            # Check if chemical exists in database
            cursor.execute("SELECT id FROM chemicals WHERE sku = ?", (sku,))
            chemical = cursor.fetchone()
            
            if not chemical:
                print(f"  [{idx}/{len(rows)}] ⚠️  SKIPPED: Chemical '{name}' (SKU: {sku}) not found in database")
                skipped_count += 1
                continue
            
            # Skip if quantity is 0 (optional - remove this if you want to record 0 quantities)
            if total_quantity == 0:
                print(f"  [{idx}/{len(rows)}] ⚠️  SKIPPED: Zero quantity for {name} ({sku})")
                skipped_count += 1
                continue
            
            try:
                # Insert check-in record
                cursor.execute("""
                    INSERT INTO checkins 
                    (sku, name, bill_no, vendor, can_quantity, no_of_cans, total_quantity, 
                     unit, batch_no, expiry_date, remark, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    sku,
                    name,
                    '',  # bill_no - empty
                    supplier,
                    can_quantity,
                    no_of_cans,
                    total_quantity,
                    unit if unit and unit != 'None' else '',
                    batch_no,
                    '',  # expiry_date - empty
                    remark,
                    checkin_timestamp
                ))
                
                success_count += 1
                print(f"  [{idx}/{len(rows)}] ✅ Added: {name} - {total_quantity} {unit}")
                
            except Exception as e:
                print(f"  [{idx}/{len(rows)}] ❌ ERROR inserting {sku}: {str(e)}")
                error_count += 1
        
        # Commit all changes
        conn.commit()
        
        print("\n" + "=" * 70)
        print("IMPORT SUMMARY")
        print("=" * 70)
        print(f"  Total Records in CSV:  {len(rows)}")
        print(f"  Successfully Imported: {success_count}")
        print(f"  Skipped (0 qty):       {skipped_count}")
        print(f"  Errors:                {error_count}")
        print("=" * 70)
        
        if success_count > 0:
            print(f"\n✅ Import completed successfully!")
            print(f"   {success_count} check-in records added for {checkin_date}")
        else:
            print(f"\n⚠️  No records were imported.")
            print(f"   All records had 0 quantity or were skipped.")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\nThis script will import check-in records from:")
    print(f"  CSV File: {csv_path.name}")
    print(f"  Date: 2026-03-31")
    print("\nNote: Only records with quantity > 0 will be imported.")
    print("      Records with 0 quantity will be skipped.\n")
    
    response = input("Do you want to proceed? (yes/no): ")
    
    if response.lower() == 'yes':
        import_checkins()
    else:
        print("\n❌ Import cancelled by user.")
