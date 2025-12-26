# Barcode Resolution Script

A Python script that resolves product barcodes to product information, finds websites that reference the barcode, and identifies nearby cosmetic/skincare stores.

## Two Approaches

This project provides two different approaches to finding nearby stores:

- **Approach 1**: Uses local CSV data (`stores.csv`) - No external APIs required
- **Approach 2**: Uses external APIs (Google Places, Yelp, or Overpass) to search for nearby stores in real-time

### Quick Start

You can use the wrapper script `resolve_barcode.py` to easily switch between approaches:

```bash
# Approach 1 (default, CSV-based)
python resolve_barcode.py --barcode 4005808210446 --country UK --city London

# Approach 2 (External API)
python resolve_barcode.py --barcode 4005808210446 --country UK --city London --approach 2 --api google
```

---

## Approach 1: CSV-Based Store Lookup (Enhanced with Data Engineering)

Uses pre-populated store data from `stores.csv` file. No external APIs or internet connection required.

**✨ Enhanced with robust data engineering features:**
- **Data Cleaning & Normalization**: Handles messy data, extra whitespace, inconsistent formatting
- **Fuzzy Matching**: Finds products even with typos or partial barcode matches
- **Data Validation**: Validates URLs, barcodes, and data formats
- **Duplicate Detection**: Removes duplicate entries intelligently
- **Country/Category Normalization**: Standardizes country codes and category names
- **Quality Reporting**: Generates detailed data quality reports and logs
- **Error Handling**: Gracefully handles missing files, encoding issues, and malformed data
- **Multiple Encoding Support**: Automatically detects and handles different file encodings

### Prerequisites

Install required dependencies:
```bash
pip install pandas openpyxl
```

Or install from requirements.txt:
```bash
pip install -r requirements.txt
```

### Usage

```bash
python resolve_barcode_approach1.py --barcode 4005808210446 --country UK --city London
```

### Arguments

- `--barcode` (required): The product barcode to resolve
- `--country` (required): Country code (e.g., UK, US, FR, DE)
- `--city` (optional): City name for more specific store matching
- `--output` (optional): Output file path (default: `output.xlsx`). Use `.csv` extension for CSV output.
- `--fuzzy-city` (default: True): Enable fuzzy city matching (handles variations like "london" vs "London")
- `--no-fuzzy-city`: Disable fuzzy city matching (exact match only)
- `--verbose`, `-v`: Enable verbose logging with detailed data quality information

### Examples

```bash
# Basic usage with Excel output
python resolve_barcode_approach1.py --barcode 4005808210446 --country UK --city London

# Output to CSV instead
python resolve_barcode_approach1.py --barcode 4005808210446 --country UK --city London --output output.csv

# Without city (searches all stores in country)
python resolve_barcode_approach1.py --barcode 4005808210446 --country UK
```

### How It Works

1. **Data Loading & Cleaning**:
   - Loads CSV files with multiple encoding support (UTF-8, Latin-1, ISO-8859-1, CP1252)
   - Normalizes barcodes (removes whitespace, validates format)
   - Normalizes country names to standard codes (e.g., "United Kingdom" → "UK")
   - Normalizes category names (e.g., "skin care" → "Skincare")
   - Removes extra whitespace and normalizes text fields
   - Detects and removes duplicate entries

2. **Product Matching**:
   - First attempts exact barcode match
   - Falls back to fuzzy matching for typos or partial matches
   - Handles barcode variations (with/without spaces, dashes, etc.)

3. **Website Lookup**:
   - Finds all websites referencing the barcode
   - Validates URL formats
   - Removes duplicate URLs

4. **Store Matching**:
   - Filters stores by country (with normalization)
   - Matches cities exactly or with fuzzy matching
   - Prioritizes stores matching product category
   - Calculates relevance scores for ranking

5. **Quality Reporting**:
   - Generates data quality summary showing:
     - Total rows processed
     - Valid rows
     - Missing values
     - Duplicates removed
     - Normalizations applied
   - Logs detailed information to `data_quality.log`

6. **Output**: Writes results to Excel or CSV with confidence levels

---

## Approach 2: External API Store Search

Uses external APIs to search for nearby stores in real-time. Requires API keys for Google Places or Yelp.

### Prerequisites

Install required dependencies:
```bash
pip install pandas openpyxl googlemaps requests
```

Or install from requirements.txt:
```bash
pip install -r requirements.txt
```

### API Setup

#### Google Places API (Recommended)

1. Get API key from [Google Cloud Console](https://console.cloud.google.com/)
2. Enable "Places API" in your project
3. Set environment variable:
   ```bash
   export GOOGLE_PLACES_API_KEY="your-api-key-here"
   ```

#### Yelp Fusion API

1. Get API key from [Yelp Developers](https://www.yelp.com/developers)
2. Set environment variable:
   ```bash
   export YELP_API_KEY="your-api-key-here"
   ```

#### Overpass API (No API Key Required)

Uses OpenStreetMap data. No setup required, but results may be limited.

### Usage

```bash
python resolve_barcode_approach2.py --barcode 4005808210446 --country UK --city London --api google
```

### Arguments

- `--barcode` (required): The product barcode to resolve
- `--country` (required): Country code (e.g., UK, US, FR, DE)
- `--city` (optional): City name for more specific store matching
- `--output` (optional): Output file path (default: `output_approach2.xlsx`)
- `--api` (optional): API provider - `google`, `yelp`, or `overpass` (default: `google`)

### Examples

```bash
# Using Google Places API
python resolve_barcode_approach2.py --barcode 4005808210446 --country UK --city London --api google

# Using Yelp API
python resolve_barcode_approach2.py --barcode 4005808210446 --country UK --city London --api yelp

# Using Overpass (no API key needed)
python resolve_barcode_approach2.py --barcode 4005808210446 --country UK --city London --api overpass

# Output to CSV
python resolve_barcode_approach2.py --barcode 4005808210446 --country UK --city London --output results.csv
```

### How It Works

1. Loads `products.csv` to match barcode to product
2. Loads `websites.csv` to find websites referencing the barcode
3. **Searches external APIs** using product brand/category to find nearby stores
4. Returns real-time store data with addresses and ratings
5. Outputs results to Excel or CSV

### API Provider Comparison

| Provider | API Key Required | Cost | Data Quality | Best For |
|----------|------------------|------|--------------|----------|
| Google Places | Yes | Pay-as-you-go | Excellent | Production use |
| Yelp | Yes | Free tier available | Good | US-focused searches |
| Overpass | No | Free | Limited | Testing/demo |

---

## Output Format

Both approaches generate a file (Excel or CSV) with the following columns:

| Column | Description |
|--------|-------------|
| barcode | The input barcode |
| product | Product name (if found) |
| brand | Brand name (if found) |
| country | Input country |
| websites | Semicolon-separated list of websites referencing the barcode |
| nearby_stores | Semicolon-separated list of nearby stores (name, city, address, rating) |
| confidence | Confidence level: High, Medium, or Low |

### Confidence Levels

- **High**: Product found + 2+ websites + stores found
- **Medium**: Product found with websites, OR websites + stores available
- **Low**: Limited or no matching data

---

## Data Files

### Required Files

Both approaches require:
- `products.csv`: Contains barcode, product_name, brand, category
- `websites.csv`: Contains barcode, website_url

### Approach 1 Only

- `stores.csv`: Contains store_name, country, city, category, address

### File Structure

```
task-1/
├── resolve_barcode.py              # Wrapper script (switches between approaches)
├── resolve_barcode_approach1.py    # CSV-based approach
├── resolve_barcode_approach2.py    # External API approach
├── products.csv                     # Product data
├── websites.csv                     # Website data
├── stores.csv                       # Store data (Approach 1 only)
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

---

## Assumptions

### Common Assumptions (Both Approaches)

1. **Barcode Matching**: 
   - Barcodes are matched exactly (after stripping whitespace)
   - If a barcode is not found in products.csv, the product and brand fields will be empty

2. **Missing Files**:
   - If CSV files are missing, the script will continue with available data
   - Missing files result in empty results for that data source

3. **Output Format**:
   - Excel output requires `pandas` and `openpyxl`
   - If Excel libraries are not available, the script falls back to CSV
   - CSV output uses UTF-8 encoding

### Approach 1 Specific

1. **Data Engineering Features**:
   - **Barcode Normalization**: Removes non-digit characters, validates format (8, 12, or 13 digits)
   - **Text Normalization**: Removes extra whitespace, standardizes case
   - **Country Normalization**: Maps country names to standard codes (e.g., "United Kingdom" → "UK", "france" → "FR")
   - **Category Normalization**: Standardizes category names (e.g., "skin care" → "Skincare", "beauty" → "Cosmetics")
   - **URL Validation**: Validates website URLs using regex patterns
   - **Duplicate Detection**: Removes duplicate products (same barcode) and duplicate website entries (same barcode+URL)
   - **Fuzzy Matching**: Uses string similarity for barcode and city matching
   - **Encoding Detection**: Automatically tries multiple encodings (UTF-8, Latin-1, ISO-8859-1, CP1252)

2. **Store Matching**:
   - Stores are filtered by country (with normalization support)
   - If city is provided, stores are matched exactly or with fuzzy matching (similarity ≥ 0.7)
   - Stores are sorted by relevance score (category match + city match)
   - Up to 5 stores are included in the output

3. **Category Matching**:
   - Store categories are normalized and matched against product categories (case-insensitive)
   - Stores with matching categories receive higher relevance scores

4. **Data Quality Reporting**:
   - Console output shows summary statistics for each CSV file
   - Detailed logs written to `data_quality.log`
   - Reports include: total rows, valid rows, missing values, duplicates removed, normalizations applied

### Approach 2 Specific

1. **API Keys**:
   - If API keys are not provided, the script will warn but continue
   - Results will be empty if API calls fail

2. **Search Query**:
   - Uses product brand and category to build search queries
   - Falls back to generic "cosmetics" or "skincare" terms if product info unavailable

3. **Store Results**:
   - Up to 10 stores are retrieved from APIs
   - Top 5 stores are included in output
   - Store ratings are included when available

---

## Data Engineering Features (Approach 1)

Approach 1 includes comprehensive data engineering capabilities to handle real-world messy data:

### Data Cleaning
- **Whitespace Handling**: Removes leading/trailing spaces, normalizes multiple spaces
- **Case Normalization**: Standardizes text case while preserving important capitalization
- **Special Character Handling**: Handles quotes, commas, and other CSV edge cases

### Data Normalization
- **Barcode Standardization**: 
  - Removes dashes, spaces, and non-digit characters
  - Validates barcode length (supports EAN-8, UPC-A, EAN-13)
  - Handles barcodes with leading zeros
- **Country Code Mapping**: 
  - "United Kingdom" / "UK" / "Great Britain" → "UK"
  - "United States" / "USA" / "U.S.A." → "US"
  - "France" / "france" → "FR"
  - And more...
- **Category Standardization**:
  - "skin care" / "skin-care" / "skin_care" → "Skincare"
  - "beauty" / "makeup" / "make-up" → "Cosmetics"
  - "hair care" / "hair-care" → "Haircare"

### Data Validation
- **URL Validation**: Checks URL format using regex patterns
- **Barcode Validation**: Verifies barcode format and length
- **Required Field Checking**: Identifies missing critical values

### Fuzzy Matching
- **Barcode Fuzzy Matching**: Finds products with similar barcodes (handles typos)
- **City Fuzzy Matching**: Matches cities with slight variations (e.g., "london" vs "London")
- **String Similarity**: Uses Jaccard similarity on character sets

### Quality Metrics
The script generates comprehensive quality reports showing:
- Total rows processed vs valid rows
- Number of missing values detected
- Duplicates identified and removed
- Normalizations applied
- Issues and warnings

### Example Output

When running with `--verbose`, you'll see:
```
============================================================
DATA QUALITY SUMMARY
============================================================

products.csv:
  Total rows processed: 9
  Valid rows: 9
  Missing values: 0
  Duplicates removed: 0
  Normalizations applied: 3

websites.csv:
  Total rows processed: 12
  Valid rows: 12
  Missing values: 0
  Duplicates removed: 0
  Normalizations applied: 0

stores.csv:
  Total rows processed: 14
  Valid rows: 14
  Missing values: 0
  Duplicates removed: 0
  Normalizations applied: 5
```

## Notes

- Both scripts are designed to handle incomplete or messy data gracefully
- Empty rows in CSV files are automatically filtered out
- Store addresses are included when available
- Approach 1 is faster and doesn't require internet/API keys
- Approach 2 provides real-time, location-based results but requires API setup
- Approach 1 includes extensive data engineering features for handling messy real-world data

---

## Which Approach Should I Use?

- **Use Approach 1** if:
  - You have a pre-populated list of stores
  - You don't want to set up API keys
  - You need offline functionality
  - You want faster execution

- **Use Approach 2** if:
  - You want real-time store discovery
  - You need location-based search
  - You want store ratings and detailed information
  - You're okay with API setup and potential costs
