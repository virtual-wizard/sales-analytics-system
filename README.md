# Sales Data Analytics System by Abdur Razzak BITSoM_BA_25071242-

## Overview
This is a Python-based data engineering tool designed to ingest raw, messy sales data, clean it according to specific business rules, enrich it with external product data using the DummyJSON API, and generate comprehensive sales reports.

## Project Structure
The project follows a modular structure:

```text
sales-analytics-system/
├── data/
│   ├── sales_data.txt          # Raw input data
│   └── enriched_sales_data.txt # Generated output with API data
├── output/
│   └── sales_report.txt        # Final detailed analysis report
├── utils/
│   ├── file_handler.py         # Handles file I/O and encoding
│   ├── data_processor.py       # Core logic for cleaning, validation, and analysis
│   └── api_handler.py          # Handles API connection and data enrichment
├── main.py                     # Entry point (orchestrator)
├── requirements.txt            # List of dependencies
└── README.md                   # Project documentation