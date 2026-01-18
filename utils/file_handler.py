import os

def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues
    Returns: list of raw lines (strings)
    """
    if not os.path.exists(filename):
        print(f"Error: The file '{filename}' was not found.")
        return []

    # The assignment asks to try different encodings
    encodings_to_try = ['utf-8', 'latin-1', 'cp1252']
    
    for encoding in encodings_to_try:
        try:
            with open(filename, 'r', encoding=encoding) as file:
                lines = file.readlines()
                
            # Filter out empty lines immediately
            clean_lines = [line.strip() for line in lines if line.strip()]
            
            # Remove the header if it exists (starts with TransactionID)
            if clean_lines and clean_lines[0].startswith('TransactionID'):
                return clean_lines[1:]
            
            return clean_lines
            
        except UnicodeDecodeError:
            # If this encoding fails, try the next one
            continue
        except Exception as e:
            print(f"Error reading file with {encoding}: {e}")
            return []
            
    print("Failed to read file with any standard encoding.")
    return []


# Abdur Razzak BITSoM_BA_25071242