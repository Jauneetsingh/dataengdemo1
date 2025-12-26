#!/usr/bin/env python3
"""
Barcode Resolution Script - Approach 1 (Enhanced with Data Engineering)
Takes a barcode and country, finds product info, websites, and nearby stores.
Includes robust data cleaning, normalization, validation, and quality reporting.
"""

import argparse
import csv
import re
import sys
import logging
from collections import defaultdict
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('data_quality.log')
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class DataQualityReport:
    """Track data quality metrics."""
    total_rows: int = 0
    valid_rows: int = 0
    missing_values: int = 0
    duplicates_removed: int = 0
    normalization_applied: int = 0
    fuzzy_matches: int = 0
    issues: List[str] = None
    
    def __post_init__(self):
        if self.issues is None:
            self.issues = []


# Country name normalization mapping
COUNTRY_NORMALIZATION = {
    'united kingdom': 'UK',
    'uk': 'UK',
    'great britain': 'UK',
    'gb': 'UK',
    'england': 'UK',
    'scotland': 'UK',
    'wales': 'UK',
    'united states': 'US',
    'usa': 'US',
    'u.s.a.': 'US',
    'france': 'FR',
    'germany': 'DE',
    'deutschland': 'DE',
    'spain': 'ES',
    'italy': 'IT',
    'netherlands': 'NL',
    'belgium': 'BE',
    'australia': 'AU',
    'canada': 'CA',
}

# Category normalization mapping
CATEGORY_NORMALIZATION = {
    'skin care': 'Skincare',
    'skin-care': 'Skincare',
    'skin_care': 'Skincare',
    'beauty': 'Cosmetics',
    'makeup': 'Cosmetics',
    'make-up': 'Cosmetics',
    'hair care': 'Haircare',
    'hair-care': 'Haircare',
    'hair_care': 'Haircare',
    'hair': 'Haircare',
}


def normalize_barcode(barcode: str) -> str:
    """
    Normalize barcode by removing whitespace, dashes, and other non-digit characters.
    Validates barcode format (typically 8, 12, or 13 digits).
    """
    if not barcode:
        return ""
    
    # Remove all non-digit characters
    cleaned = re.sub(r'[^\d]', '', str(barcode))
    
    # Validate length (EAN-8, UPC-A, EAN-13 are common)
    if cleaned and len(cleaned) not in [8, 12, 13]:
        logger.warning(f"Barcode '{barcode}' has unusual length: {len(cleaned)}")
    
    return cleaned


def normalize_text(text: str, preserve_case: bool = False) -> str:
    """
    Normalize text by removing extra whitespace, trimming, and optionally lowercasing.
    """
    if not text:
        return ""
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    
    if not preserve_case:
        text = text.lower()
    
    return text


def normalize_country(country: str) -> str:
    """Normalize country name to standard code."""
    if not country:
        return ""
    
    country_lower = normalize_text(country, preserve_case=False)
    
    # Direct lookup
    if country_lower in COUNTRY_NORMALIZATION:
        return COUNTRY_NORMALIZATION[country_lower]
    
    # Check if it's already a valid code
    if country.upper() in COUNTRY_NORMALIZATION.values():
        return country.upper()
    
    # Return normalized version
    return country.upper()


def normalize_category(category: str) -> str:
    """Normalize category name to standard format."""
    if not category:
        return ""
    
    category_lower = normalize_text(category, preserve_case=False)
    
    # Direct lookup
    if category_lower in CATEGORY_NORMALIZATION:
        return CATEGORY_NORMALIZATION[category_lower]
    
    # Capitalize first letter of each word
    return category.title()


def validate_url(url: str) -> bool:
    """Validate URL format."""
    if not url:
        return False
    
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return bool(url_pattern.match(url.strip()))


def calculate_string_similarity(str1: str, str2: str) -> float:
    """
    Calculate simple similarity ratio between two strings (0.0 to 1.0).
    Uses Jaccard similarity on character n-grams.
    """
    if not str1 or not str2:
        return 0.0
    
    str1 = normalize_text(str1)
    str2 = normalize_text(str2)
    
    if str1 == str2:
        return 1.0
    
    # Simple character-based similarity
    set1 = set(str1)
    set2 = set(str2)
    
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    
    if union == 0:
        return 0.0
    
    return intersection / union


def load_csv_robust(filepath: Path, expected_columns: Optional[List[str]] = None) -> Tuple[List[Dict], DataQualityReport]:
    """
    Load CSV file with robust error handling, data cleaning, and quality reporting.
    """
    report = DataQualityReport()
    
    if not filepath.exists():
        logger.warning(f"File not found: {filepath}")
        return [], report
    
    try:
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        content = None
        
        for encoding in encodings:
            try:
                with open(filepath, 'r', encoding=encoding) as f:
                    content = f.read()
                logger.info(f"Successfully read {filepath} with encoding: {encoding}")
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            logger.error(f"Could not read {filepath} with any encoding")
            return [], report
        
        # Parse CSV with error handling
        reader = csv.DictReader(content.splitlines())
        rows = []
        seen_combinations = set()  # Track unique row combinations
        
        for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
            report.total_rows += 1
            
            # Skip completely empty rows
            if not any(row.values()):
                continue
            
            # Clean and normalize row
            cleaned_row = {}
            has_missing = False
            
            for key, value in row.items():
                # Normalize column names (handle case variations, whitespace)
                normalized_key = normalize_text(key, preserve_case=True).strip()
                cleaned_row[normalized_key] = value
            
            # Check for missing critical values
            if expected_columns:
                for col in expected_columns:
                    if col not in cleaned_row or not cleaned_row[col] or not cleaned_row[col].strip():
                        has_missing = True
                        report.missing_values += 1
                        logger.debug(f"Row {row_num}: Missing value for '{col}'")
            
            # Apply normalization
            if 'barcode' in cleaned_row:
                original = cleaned_row['barcode']
                cleaned_row['barcode'] = normalize_barcode(cleaned_row['barcode'])
                if original != cleaned_row['barcode']:
                    report.normalization_applied += 1
            
            if 'country' in cleaned_row:
                original = cleaned_row['country']
                cleaned_row['country'] = normalize_country(cleaned_row['country'])
                if original != cleaned_row['country']:
                    report.normalization_applied += 1
            
            if 'category' in cleaned_row:
                original = cleaned_row['category']
                cleaned_row['category'] = normalize_category(cleaned_row['category'])
                if original != cleaned_row['category']:
                    report.normalization_applied += 1
            
            # Normalize text fields
            for key in ['product_name', 'brand', 'store_name', 'city', 'address']:
                if key in cleaned_row:
                    cleaned_row[key] = normalize_text(cleaned_row[key], preserve_case=True)
            
            # Check for duplicates (for products: barcode must be unique; for websites: barcode+url must be unique)
            if 'barcode' in cleaned_row and cleaned_row['barcode']:
                # For products, barcode should be unique
                if 'product_name' in cleaned_row:
                    row_key = cleaned_row['barcode']
                    if row_key in seen_combinations:
                        report.duplicates_removed += 1
                        logger.debug(f"Row {row_num}: Duplicate product barcode '{row_key}' removed")
                        continue
                    seen_combinations.add(row_key)
                # For websites, barcode+url combination should be unique
                elif 'website_url' in cleaned_row:
                    row_key = (cleaned_row['barcode'], cleaned_row.get('website_url', ''))
                    if row_key in seen_combinations:
                        report.duplicates_removed += 1
                        logger.debug(f"Row {row_num}: Duplicate website entry removed")
                        continue
                    seen_combinations.add(row_key)
            
            # Validate URLs if present
            if 'website_url' in cleaned_row:
                url = cleaned_row['website_url']
                if url and not validate_url(url):
                    logger.warning(f"Row {row_num}: Invalid URL format: {url}")
                    report.issues.append(f"Invalid URL in row {row_num}: {url}")
            
            if not has_missing or not expected_columns:  # Include row if no critical columns or if not missing
                rows.append(cleaned_row)
                report.valid_rows += 1
        
        logger.info(f"Loaded {len(rows)} valid rows from {filepath.name} "
                   f"(Total: {report.total_rows}, Valid: {report.valid_rows}, "
                   f"Duplicates removed: {report.duplicates_removed})")
        
        return rows, report
    
    except Exception as e:
        logger.error(f"Error loading {filepath}: {e}", exc_info=True)
        report.issues.append(f"Error loading file: {str(e)}")
        return [], report


def find_product_fuzzy(barcode: str, products: List[Dict], similarity_threshold: float = 0.8) -> Tuple[Optional[Dict], bool]:
    """
    Find product with exact match first, then fuzzy matching.
    Returns (product_dict, is_fuzzy_match).
    """
    normalized_barcode = normalize_barcode(barcode)
    
    # First try exact match
    for product in products:
        product_barcode = normalize_barcode(product.get('barcode', ''))
        if product_barcode == normalized_barcode:
            return product, False
    
    # Try fuzzy matching (for typos, missing digits, etc.)
    best_match = None
    best_similarity = 0.0
    
    for product in products:
        product_barcode = normalize_barcode(product.get('barcode', ''))
        if not product_barcode:
            continue
        
        similarity = calculate_string_similarity(normalized_barcode, product_barcode)
        
        # Also check if one barcode contains the other (partial match)
        if normalized_barcode in product_barcode or product_barcode in normalized_barcode:
            similarity = max(similarity, 0.9)
        
        if similarity > best_similarity and similarity >= similarity_threshold:
            best_similarity = similarity
            best_match = product
    
    if best_match:
        logger.info(f"Fuzzy match found for barcode '{barcode}' with similarity {best_similarity:.2f}")
        return best_match, True
    
    return None, False


def find_websites_robust(barcode: str, websites: List[Dict]) -> List[str]:
    """
    Find websites with fuzzy barcode matching support.
    """
    normalized_barcode = normalize_barcode(barcode)
    matching_websites = []
    seen_urls = set()
    
    for website in websites:
        website_barcode = normalize_barcode(website.get('barcode', ''))
        
        # Exact match
        if website_barcode == normalized_barcode:
            url = website.get('website_url', '').strip()
            if url and url not in seen_urls:
                if validate_url(url):
                    matching_websites.append(url)
                    seen_urls.add(url)
                else:
                    logger.warning(f"Invalid URL skipped: {url}")
        
        # Fuzzy match (for similar barcodes)
        elif website_barcode:
            similarity = calculate_string_similarity(normalized_barcode, website_barcode)
            if similarity >= 0.9:  # High threshold for fuzzy matching websites
                url = website.get('website_url', '').strip()
                if url and url not in seen_urls:
                    matching_websites.append(url)
                    seen_urls.add(url)
                    logger.debug(f"Fuzzy website match: {url} (similarity: {similarity:.2f})")
    
    return matching_websites


def find_nearby_stores_robust(
    country: str,
    city: Optional[str],
    product_category: Optional[str],
    stores: List[Dict],
    fuzzy_city: bool = True
) -> List[Dict]:
    """
    Find nearby stores with robust matching including fuzzy city matching.
    """
    normalized_country = normalize_country(country)
    normalized_city = normalize_text(city, preserve_case=True) if city else None
    normalized_category = normalize_category(product_category) if product_category else None
    
    matching_stores = []
    
    for store in stores:
        store_country = normalize_country(store.get('country', ''))
        store_city = normalize_text(store.get('city', ''), preserve_case=True)
        store_category = normalize_category(store.get('category', ''))
        
        # Country must match
        if store_country != normalized_country:
            continue
        
        # City matching (exact or fuzzy)
        city_match = True
        if normalized_city:
            if fuzzy_city:
                # Exact match
                if store_city.upper() == normalized_city.upper():
                    city_match = True
                # Fuzzy match (similarity > 0.7)
                elif calculate_string_similarity(store_city, normalized_city) >= 0.7:
                    city_match = True
                    logger.debug(f"Fuzzy city match: '{store_city}' ~ '{normalized_city}'")
                else:
                    city_match = False
            else:
                city_match = (store_city.upper() == normalized_city.upper())
        
        if not city_match:
            continue
        
        # Add store with category match info
        store_copy = store.copy()
        category_match = (
            normalized_category and 
            store_category.lower() == normalized_category.lower()
        )
        store_copy['category_match'] = category_match
        
        # Calculate relevance score
        relevance_score = 0
        if category_match:
            relevance_score += 10
        if normalized_city and store_city.upper() == normalized_city.upper():
            relevance_score += 5
        elif normalized_city:
            relevance_score += 2  # Fuzzy city match
        
        store_copy['relevance_score'] = relevance_score
        matching_stores.append(store_copy)
    
    # Sort by relevance score (category match, then exact city match)
    matching_stores.sort(
        key=lambda x: (-x.get('relevance_score', 0), x.get('store_name', ''))
    )
    
    return matching_stores


def calculate_confidence_enhanced(
    product_found: bool,
    product_fuzzy: bool,
    website_count: int,
    store_count: int,
    category_matches: int
) -> str:
    """
    Enhanced confidence calculation considering data quality.
    """
    base_score = 0
    
    if product_found:
        base_score += 3
        if not product_fuzzy:  # Exact match is better
            base_score += 1
    
    if website_count >= 3:
        base_score += 3
    elif website_count >= 2:
        base_score += 2
    elif website_count >= 1:
        base_score += 1
    
    if category_matches > 0:
        base_score += 2
    elif store_count > 0:
        base_score += 1
    
    if base_score >= 7:
        return "High"
    elif base_score >= 4:
        return "Medium"
    else:
        return "Low"


def format_store_info(stores: List[Dict]) -> str:
    """Format store information as a semicolon-separated string."""
    if not stores:
        return ""
    
    formatted = []
    for store in stores[:5]:  # Limit to top 5 stores
        name = store.get('store_name', '')
        city = store.get('city', '')
        address = store.get('address', '')
        if name:
            store_str = name
            if city:
                store_str += f" ({city})"
            if address:
                store_str += f" - {address}"
            formatted.append(store_str)
    
    return "; ".join(formatted)


def write_output_csv(results: List[Dict], output_path: Path):
    """Write results to CSV file."""
    if not results:
        print("No results to write.")
        return
    
    fieldnames = ['barcode', 'product', 'brand', 'country', 'websites', 'nearby_stores', 'confidence']
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    
    print(f"Results written to {output_path}")


def write_output_excel(results: List[Dict], output_path: Path):
    """Write results to Excel file."""
    try:
        import pandas as pd
    except ImportError:
        print("pandas and openpyxl are required for Excel output. Falling back to CSV.")
        write_output_csv(results, output_path.with_suffix('.csv'))
        return
    
    if not results:
        print("No results to write.")
        return
    
    df = pd.DataFrame(results)
    df.to_excel(output_path, index=False, engine='openpyxl')
    print(f"Results written to {output_path}")


def print_data_quality_summary(reports: Dict[str, DataQualityReport]):
    """Print summary of data quality across all files."""
    print("\n" + "="*60)
    print("DATA QUALITY SUMMARY")
    print("="*60)
    
    for filename, report in reports.items():
        print(f"\n{filename}:")
        print(f"  Total rows processed: {report.total_rows}")
        print(f"  Valid rows: {report.valid_rows}")
        print(f"  Missing values: {report.missing_values}")
        print(f"  Duplicates removed: {report.duplicates_removed}")
        print(f"  Normalizations applied: {report.normalization_applied}")
        if report.issues:
            print(f"  Issues found: {len(report.issues)}")
            for issue in report.issues[:5]:  # Show first 5 issues
                print(f"    - {issue}")
            if len(report.issues) > 5:
                print(f"    ... and {len(report.issues) - 5} more (see data_quality.log)")
    
    print("\n" + "="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Resolve barcode to product, websites, and nearby stores (Enhanced with Data Engineering)'
    )
    parser.add_argument('--barcode', required=True, help='Product barcode')
    parser.add_argument('--country', required=True, help='Country code (e.g., UK, US, FR)')
    parser.add_argument('--city', help='City name (optional)')
    parser.add_argument('--output', default='output.xlsx', 
                       help='Output file path (default: output.xlsx)')
    parser.add_argument('--fuzzy-city', action='store_true', default=True,
                       help='Enable fuzzy city matching (default: True)')
    parser.add_argument('--no-fuzzy-city', dest='fuzzy_city', action='store_false',
                       help='Disable fuzzy city matching')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    logger.info("="*60)
    logger.info("BARCODE RESOLUTION - APPROACH 1 (ENHANCED)")
    logger.info("="*60)
    logger.info(f"Barcode: {args.barcode}")
    logger.info(f"Country: {args.country}")
    logger.info(f"City: {args.city or 'Not specified'}")
    
    # Load data files with robust error handling
    script_dir = Path(__file__).parent
    quality_reports = {}
    
    logger.info("\nLoading data files...")
    products, products_report = load_csv_robust(
        script_dir / 'products.csv',
        expected_columns=['barcode']
    )
    quality_reports['products.csv'] = products_report
    
    websites, websites_report = load_csv_robust(
        script_dir / 'websites.csv',
        expected_columns=['barcode', 'website_url']
    )
    quality_reports['websites.csv'] = websites_report
    
    stores, stores_report = load_csv_robust(
        script_dir / 'stores.csv',
        expected_columns=['store_name', 'country']
    )
    quality_reports['stores.csv'] = stores_report
    
    # Print data quality summary
    print_data_quality_summary(quality_reports)
    
    # Find product with fuzzy matching
    logger.info(f"\nSearching for product with barcode: {args.barcode}")
    product, is_fuzzy = find_product_fuzzy(args.barcode, products)
    product_name = product.get('product_name', '') if product else ''
    brand = product.get('brand', '') if product else ''
    category = product.get('category', '') if product else None
    
    if product:
        match_type = "fuzzy" if is_fuzzy else "exact"
        logger.info(f"Product found ({match_type} match): {product_name} by {brand}")
    else:
        logger.warning("Product not found for barcode")
    
    # Find websites
    logger.info(f"\nSearching for websites...")
    website_list = find_websites_robust(args.barcode, websites)
    websites_str = "; ".join(website_list) if website_list else ""
    logger.info(f"Found {len(website_list)} websites")
    
    # Find nearby stores
    logger.info(f"\nSearching for nearby stores...")
    nearby_stores = find_nearby_stores_robust(
        args.country,
        args.city,
        category,
        stores,
        fuzzy_city=args.fuzzy_city
    )
    stores_str = format_store_info(nearby_stores)
    logger.info(f"Found {len(nearby_stores)} nearby stores")
    
    # Count category matches
    category_matches = sum(1 for s in nearby_stores if s.get('category_match', False))
    
    # Calculate confidence
    confidence = calculate_confidence_enhanced(
        product is not None,
        is_fuzzy,
        len(website_list),
        len(nearby_stores),
        category_matches
    )
    
    logger.info(f"\nConfidence level: {confidence}")
    
    # Prepare result
    result = {
        'barcode': args.barcode,
        'product': product_name,
        'brand': brand,
        'country': args.country,
        'websites': websites_str,
        'nearby_stores': stores_str,
        'confidence': confidence
    }
    
    # Write output
    output_path = Path(args.output)
    if output_path.suffix.lower() == '.xlsx':
        write_output_excel([result], output_path)
    else:
        write_output_csv([result], output_path)
    
    logger.info("\nProcessing complete!")


if __name__ == '__main__':
    main()
