import requests
import time

def fetch_all_products():
    """
    Fetches all products from DummyJSON API
    """
    url = 'https://dummyjson.com/products?limit=100'
    print(f"   (Connecting to {url}...)")
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            products = data.get('products', [])
            return products
        else:
            print(f"   API Error: Status code {response.status_code}")
            return []
            
    except Exception as e:
        print(f"   Connection failed: {e}")
        return []

def create_product_mapping(api_products):
    """
    Creates a mapping of product IDs to product info
    """
    mapping = {}
    for p in api_products:
        p_id = p.get('id')
        if p_id:
            mapping[p_id] = {
                'title': p.get('title'),
                'category': p.get('category'),
                'brand': p.get('brand'),
                'rating': p.get('rating')
            }
    return mapping

def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product information
    """
    enriched_data = []
    
    for record in transactions:
        # Create a copy so we don't mess up the original
        new_record = record.copy()
        
        # Logic: Extract numeric ID from ProductID (e.g., P101 -> 101)
        raw_p_id = record.get('ProductID', '')
        
        # Remove 'P' and try to convert to int
        numeric_id = -1
        if raw_p_id.startswith('P'):
            try:
                numeric_id = int(raw_p_id[1:])
            except ValueError:
                pass
        
        # Check if we have this ID in our API data
        if numeric_id in product_mapping:
            api_info = product_mapping[numeric_id]
            new_record['API_Category'] = api_info['category']
            new_record['API_Brand'] = api_info['brand']
            new_record['API_Rating'] = api_info['rating']
            new_record['API_Match'] = True
        else:
            new_record['API_Category'] = None
            new_record['API_Brand'] = None
            new_record['API_Rating'] = None
            new_record['API_Match'] = False
            
        enriched_data.append(new_record)
        
    return enriched_data

def save_enriched_data(enriched_transactions, filename='data/enriched_sales_data.txt'):
    """
    Saves enriched transactions back to file with pipe delimiter
    """
    try:
        header = "TransactionID|Date|ProductID|ProductName|Quantity|UnitPrice|CustomerID|Region|API_Category|API_Brand|API_Rating|API_Match"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(header + "\n")
            
            for t in enriched_transactions:
                # Helper to handle None values safely
                cat = t.get('API_Category') if t.get('API_Category') else "N/A"
                brand = t.get('API_Brand') if t.get('API_Brand') else "N/A"
                rating = str(t.get('API_Rating')) if t.get('API_Rating') else "0.0"
                match = str(t.get('API_Match'))
                
                line = f"{t['TransactionID']}|{t['Date']}|{t['ProductID']}|{t['ProductName']}|{t['Quantity']}|{t['UnitPrice']}|{t['CustomerID']}|{t['Region']}|{cat}|{brand}|{rating}|{match}"
                f.write(line + "\n")
                
        return True
    except Exception as e:
        print(f"Error saving enriched data: {e}")
        return False

# Abdur Razzak BITSoM_BA_25071242