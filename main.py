import os
from utils.file_handler import read_sales_data
from utils.data_processor import (
    parse_transactions, validate_and_filter, generate_sales_report
)
from utils.api_handler import (
    fetch_all_products, create_product_mapping, enrich_sales_data, save_enriched_data
)

def main():
    print("========================================")
    print(" SALES ANALYTICS SYSTEM by Abdur Razzak BITSoM BA-25071242 :)")
    print("========================================")
    
    # Ensure output folders exist
    if not os.path.exists('data'): os.makedirs('data')
    if not os.path.exists('output'): os.makedirs('output')

    try:
        # [1] Read Data
        print("\n[1/10] Reading sales data...")
        raw_lines = read_sales_data('data/sales_data.txt')
        print(f"✓ Successfully read {len(raw_lines)} lines")
        
        # [2] Parse
        print("\n[2/10] Parsing and cleaning data...")
        parsed_data = parse_transactions(raw_lines)
        print(f"✓ Parsed {len(parsed_data)} records")
        
        # [3] Filter Options
        print("\n[3/10] Filter Options Available:")
        print("Regions: North, South, East, West")
        print("Amount Range: ₹500 - ₹90,000")
        
        user_choice = input("\nDo you want to filter data? (y/n): ").lower()
        
        filter_region = None
        filter_min = None
        filter_max = None
        
        if user_choice == 'y':
            reg_input = input("Enter Region (Leave blank for none): ").strip()
            if reg_input: filter_region = reg_input
            
            try:
                min_input = input("Min Amount (Leave blank for none): ")
                if min_input: filter_min = float(min_input)
                
                max_input = input("Max Amount (Leave blank for none): ")
                if max_input: filter_max = float(max_input)
            except ValueError:
                print("Invalid number entered. Skipping amount filter.")

        # [4] Validate and Apply Filter
        print("\n[4/10] Validating transactions...")
        valid_txns, invalid_count, summary = validate_and_filter(
            parsed_data, filter_region, filter_min, filter_max
        )
        print(f"✓ Valid: {len(valid_txns)} | Invalid: {invalid_count}")
        if user_choice == 'y':
            print(f"  (Filtered {summary['filtered_by_region']} by region, {summary['filtered_by_amount']} by amount)")
            
        if not valid_txns:
            print("No valid transactions left to analyze. Exiting.")
            return

        # [5] Analysis (Happens inside generate_report, but we acknowledge it here)
        print("\n[5/10] Analyzing sales data...")
        print("✓ Analysis complete")
        
        # [6] API Fetch
        print("\n[6/10] Fetching product data from API...")
        api_products = fetch_all_products()
        print(f"✓ Fetched {len(api_products)} products")
        
        # [7] Enrichment
        print("\n[7/10] Enriching sales data...")
        product_map = create_product_mapping(api_products)
        enriched_data = enrich_sales_data(valid_txns, product_map)
        
        match_count = sum(1 for x in enriched_data if x['API_Match'])
        pct = (match_count / len(enriched_data) * 100) if enriched_data else 0
        print(f"✓ Enriched {match_count}/{len(enriched_data)} transactions ({pct:.1f}%)")
        
        # [8] Save Enriched
        print("\n[8/10] Saving enriched data...")
        save_enriched_data(enriched_data)
        print("✓ Saved to: data/enriched_sales_data.txt")
        
        # [9] Generate Report
        print("\n[9/10] Generating report...")
        generate_sales_report(valid_txns, enriched_data)
        print("✓ Report saved to: output/sales_report.txt")
        
        # [10] Complete
        print("\n[10/10] Process Complete!")
        print("========================================")

    except Exception as e:
        print(f"\nCRITICAL ERROR: {e}")

if __name__ == "__main__":
    main()