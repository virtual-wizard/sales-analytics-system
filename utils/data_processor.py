import datetime

def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries
    """
    parsed_data = []
    
    for line in raw_lines:
        parts = line.split('|')
        
        # Basic check for column count (expecting 8)
        if len(parts) < 8:
            continue
            
        # Extract raw strings
        t_id, date, p_id, p_name, qty_str, price_str, c_id, region = parts[:8]
        
        # CLEANING: Remove commas from product name
        clean_p_name = p_name.replace(',', '')
        
        # CLEANING: Remove commas from numbers
        clean_qty_str = qty_str.replace(',', '')
        clean_price_str = price_str.replace(',', '')
        
        try:
            quantity = int(clean_qty_str)
            unit_price = float(clean_price_str)
        except ValueError:
            # If number conversion fails, skip this row
            continue
            
        record = {
            'TransactionID': t_id.strip(),
            'Date': date.strip(),
            'ProductID': p_id.strip(),
            'ProductName': clean_p_name.strip(),
            'Quantity': quantity,
            'UnitPrice': unit_price,
            'CustomerID': c_id.strip(),
            'Region': region.strip()
        }
        parsed_data.append(record)
        
    return parsed_data

def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters
    """
    valid_txns = []
    invalid_count = 0
    
    # Track stats for the return tuple
    total_input = len(transactions)
    filtered_by_region_count = 0
    filtered_by_amount_count = 0
    
    for t in transactions:
        # --- VALIDATION RULES ---
        is_valid = True
        
        # 1. Quantity and Price > 0
        if t['Quantity'] <= 0 or t['UnitPrice'] <= 0:
            is_valid = False
            
        # 2. Missing required fields (check empty strings)
        if not t['CustomerID'] or not t['Region']:
            is_valid = False
            
        # 3. ID Formats
        if not t['TransactionID'].startswith('T'): is_valid = False
        if not t['ProductID'].startswith('P'): is_valid = False
        if not t['CustomerID'].startswith('C'): is_valid = False
        
        if not is_valid:
            invalid_count += 1
            continue
            
        # --- FILTERING ---
        
        # Filter by Region
        if region and t['Region'].lower() != region.lower():
            filtered_by_region_count += 1
            continue
            
        # Filter by Amount (Quantity * Price)
        total_amt = t['Quantity'] * t['UnitPrice']
        
        if min_amount is not None and total_amt < min_amount:
            filtered_by_amount_count += 1
            continue
            
        if max_amount is not None and total_amt > max_amount:
            filtered_by_amount_count += 1
            continue
            
        # If we passed everything, add to list
        valid_txns.append(t)
        
    summary = {
        'total_input': total_input,
        'invalid': invalid_count,
        'filtered_by_region': filtered_by_region_count,
        'filtered_by_amount': filtered_by_amount_count,
        'final_count': len(valid_txns)
    }
    
    return valid_txns, invalid_count, summary

# --- ANALYSIS FUNCTIONS ---

def calculate_total_revenue(transactions):
    total = 0.0
    for t in transactions:
        total += (t['Quantity'] * t['UnitPrice'])
    return total

def region_wise_sales(transactions):
    stats = {}
    total_overall = calculate_total_revenue(transactions)
    
    for t in transactions:
        reg = t['Region']
        sales = t['Quantity'] * t['UnitPrice']
        
        if reg not in stats:
            stats[reg] = {'total_sales': 0.0, 'transaction_count': 0, 'percentage': 0.0}
            
        stats[reg]['total_sales'] += sales
        stats[reg]['transaction_count'] += 1
        
    # Calculate percentages
    if total_overall > 0:
        for reg in stats:
            pct = (stats[reg]['total_sales'] / total_overall) * 100
            stats[reg]['percentage'] = round(pct, 2)
            
    return stats

def top_selling_products(transactions, n=5):
    # Dictionary to hold temp data: { 'Product': [qty, revenue] }
    temp = {}
    for t in transactions:
        p_name = t['ProductName']
        qty = t['Quantity']
        rev = qty * t['UnitPrice']
        
        if p_name not in temp:
            temp[p_name] = {'qty': 0, 'rev': 0.0}
        
        temp[p_name]['qty'] += qty
        temp[p_name]['rev'] += rev
        
    # Convert to list of tuples for sorting
    result = []
    for name, data in temp.items():
        result.append( (name, data['qty'], data['rev']) )
        
    # Sort by Quantity (index 1) descending
    result.sort(key=lambda x: x[1], reverse=True)
    
    return result[:n]

def customer_analysis(transactions):
    cust_stats = {}
    for t in transactions:
        c_id = t['CustomerID']
        amount = t['Quantity'] * t['UnitPrice']
        p_name = t['ProductName']
        
        if c_id not in cust_stats:
            cust_stats[c_id] = {
                'total_spent': 0.0,
                'purchase_count': 0,
                'products_bought': []
            }
            
        cust_stats[c_id]['total_spent'] += amount
        cust_stats[c_id]['purchase_count'] += 1
        if p_name not in cust_stats[c_id]['products_bought']:
            cust_stats[c_id]['products_bought'].append(p_name)
            
    # Calculate AOV
    for c_id in cust_stats:
        data = cust_stats[c_id]
        if data['purchase_count'] > 0:
            avg = data['total_spent'] / data['purchase_count']
            data['avg_order_value'] = round(avg, 2)
        else:
            data['avg_order_value'] = 0.0
            
    return cust_stats

def daily_sales_trend(transactions):
    trend = {}
    for t in transactions:
        date = t['Date']
        amount = t['Quantity'] * t['UnitPrice']
        c_id = t['CustomerID']
        
        if date not in trend:
            trend[date] = {'revenue': 0.0, 'transaction_count': 0, 'customers': []}
            
        trend[date]['revenue'] += amount
        trend[date]['transaction_count'] += 1
        if c_id not in trend[date]['customers']:
            trend[date]['customers'].append(c_id)
            
    # Final cleanup (count unique customers)
    final_trend = {}
    for date, data in trend.items():
        final_trend[date] = {
            'revenue': data['revenue'],
            'transaction_count': data['transaction_count'],
            'unique_customers': len(data['customers'])
        }
        
    # Sort by date
    return dict(sorted(final_trend.items()))

def low_performing_products(transactions, threshold=10):
    # Reuse logic from top sellers but sort differently
    temp = {}
    for t in transactions:
        p_name = t['ProductName']
        qty = t['Quantity']
        rev = qty * t['UnitPrice']
        
        if p_name not in temp:
            temp[p_name] = {'qty': 0, 'rev': 0.0}
        temp[p_name]['qty'] += qty
        temp[p_name]['rev'] += rev

    low_performers = []
    for name, data in temp.items():
        if data['qty'] < threshold:
            low_performers.append( (name, data['qty'], data['rev']) )
            
    # Sort by Quantity ascending
    low_performers.sort(key=lambda x: x[1])
    return low_performers

def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    """
    Generates the comprehensive text report
    """
    # 1. Gather all data
    total_rev = calculate_total_revenue(transactions)
    total_txns = len(transactions)
    avg_order = total_rev / total_txns if total_txns > 0 else 0
    
    dates = [t['Date'] for t in transactions]
    date_range = f"{min(dates)} to {max(dates)}" if dates else "N/A"
    
    reg_stats = region_wise_sales(transactions)
    top_prods = top_selling_products(transactions)
    cust_data = customer_analysis(transactions)
    
    # Sort customers by spend for the report
    sorted_cust = sorted(cust_data.items(), key=lambda x: x[1]['total_spent'], reverse=True)[:5]
    
    daily_stats = daily_sales_trend(transactions)
    
    # API Stats
    enriched_count = sum(1 for t in enriched_transactions if t.get('API_Match'))
    success_rate = (enriched_count / len(enriched_transactions) * 100) if enriched_transactions else 0
    
    # 2. Write File
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("============================================\n")
        f.write("           SALES ANALYTICS REPORT\n")
        f.write(f"      Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"      Records Processed: {total_txns}\n")
        f.write("============================================\n\n")
        
        f.write("OVERALL SUMMARY\n")
        f.write("--------------------------------------------\n")
        f.write(f"Total Revenue:       ₹{total_rev:,.2f}\n")
        f.write(f"Total Transactions:  {total_txns}\n")
        f.write(f"Average Order Value: ₹{avg_order:,.2f}\n")
        f.write(f"Date Range:          {date_range}\n\n")
        
        f.write("REGION-WISE PERFORMANCE\n")
        f.write("--------------------------------------------\n")
        f.write(f"{'Region':<10} {'Sales':<15} {'% of Total':<12} {'Transactions'}\n")
        # Sort regions by sales
        sorted_regions = sorted(reg_stats.items(), key=lambda x: x[1]['total_sales'], reverse=True)
        for r, data in sorted_regions:
            f.write(f"{r:<10} ₹{data['total_sales']:<14,.2f} {data['percentage']:<11}% {data['transaction_count']}\n")
        f.write("\n")
        
        f.write("TOP 5 PRODUCTS\n")
        f.write("--------------------------------------------\n")
        f.write(f"{'Rank':<5} {'Product Name':<20} {'Qty Sold':<10} {'Revenue'}\n")
        for i, (name, qty, rev) in enumerate(top_prods, 1):
            f.write(f"{i:<5} {name:<20} {qty:<10} ₹{rev:,.2f}\n")
        f.write("\n")
        
        f.write("TOP 5 CUSTOMERS\n")
        f.write("--------------------------------------------\n")
        f.write(f"{'Rank':<5} {'Customer ID':<15} {'Total Spent':<15} {'Orders'}\n")
        for i, (cid, data) in enumerate(sorted_cust, 1):
            f.write(f"{i:<5} {cid:<15} ₹{data['total_spent']:<14,.2f} {data['purchase_count']}\n")
        f.write("\n")
        
        f.write("API ENRICHMENT SUMMARY\n")
        f.write("--------------------------------------------\n")
        f.write(f"Total Enriched: {enriched_count}\n")
        f.write(f"Success Rate:   {success_rate:.1f}%\n")

# Abdur Razzak BITSoM_BA_25071242