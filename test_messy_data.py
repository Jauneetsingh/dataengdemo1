#!/usr/bin/env python3
"""
Test script to demonstrate data engineering capabilities with messy data.
Creates sample messy CSV files and tests the enhanced approach.
"""

import csv
from pathlib import Path

# Create messy products.csv
messy_products = [
    {'barcode': '4005808210446', 'product_name': 'Nivea Soft Moisturizing Cream', 'brand': 'Nivea', 'category': 'Skincare'},
    {'barcode': ' 4005808210453 ', 'product_name': '  Nivea Creme  ', 'brand': 'NIVEA', 'category': 'skin care'},  # Extra spaces, case issues
    {'barcode': '4005808210460', 'product_name': 'Nivea Sun SPF 50', 'brand': 'Nivea', 'category': 'Skincare'},
    {'barcode': '1234567890123', 'product_name': 'Maybelline Mascara', 'brand': 'Maybelline', 'category': 'Cosmetics'},
    {'barcode': '1234567890130', 'product_name': 'Maybelline Foundation', 'brand': 'Maybelline', 'category': 'beauty'},  # Category variation
    {'barcode': '9876543210987', 'product_name': "L'Oreal Shampoo", 'brand': "L'Oreal", 'category': 'hair care'},  # Category variation
    {'barcode': '9876543210994', 'product_name': "L'Oreal Conditioner", 'brand': "L'Oreal", 'category': 'Haircare'},
    {'barcode': '5555555555555', 'product_name': 'The Ordinary Serum', 'brand': 'The Ordinary', 'category': 'Skincare'},
    {'barcode': '5555555555562', 'product_name': 'The Ordinary Retinol', 'brand': 'The Ordinary', 'category': 'Skincare'},
    {'barcode': '', 'product_name': 'Invalid Product', 'brand': 'Test', 'category': 'Test'},  # Missing barcode
    {'barcode': '4005808210446', 'product_name': 'Duplicate Barcode', 'brand': 'Duplicate', 'category': 'Test'},  # Duplicate
]

# Create messy websites.csv
messy_websites = [
    {'barcode': '4005808210446', 'website_url': 'https://www.boots.com/nivea-soft'},
    {'barcode': ' 4005808210446 ', 'website_url': '  https://www.superdrug.com/nivea-soft-cream  '},  # Extra spaces
    {'barcode': '4005808210446', 'website_url': 'https://www.amazon.co.uk/nivea-soft'},
    {'barcode': '4005808210446', 'website_url': 'https://www.tesco.com/nivea-soft'},
    {'barcode': '4005808210453', 'website_url': 'https://www.boots.com/nivea-creme'},
    {'barcode': '4005808210453', 'website_url': 'invalid-url'},  # Invalid URL
    {'barcode': '1234567890123', 'website_url': 'https://www.boots.com/maybelline-mascara'},
    {'barcode': '1234567890123', 'website_url': 'https://www.superdrug.com/maybelline-mascara'},
    {'barcode': '1234567890130', 'website_url': 'https://www.boots.com/maybelline-foundation'},
    {'barcode': '9876543210987', 'website_url': 'https://www.boots.com/loreal-shampoo'},
    {'barcode': '5555555555555', 'website_url': 'https://www.cultbeauty.co.uk/the-ordinary-serum'},
    {'barcode': '5555555555555', 'website_url': 'https://www.boots.com/the-ordinary-serum'},
]

# Create messy stores.csv
messy_stores = [
    {'store_name': 'Boots London Oxford Street', 'country': 'UK', 'city': 'London', 'category': 'Skincare', 'address': '123 Oxford Street, London'},
    {'store_name': '  Boots Manchester  ', 'country': 'united kingdom', 'city': '  Manchester  ', 'category': 'skin care', 'address': '45 Market Street, Manchester'},  # Country/category variations
    {'store_name': 'Superdrug London', 'country': 'UK', 'city': 'London', 'category': 'Cosmetics', 'address': '78 High Street, London'},
    {'store_name': 'Superdrug Birmingham', 'country': 'UK', 'city': 'Birmingham', 'category': 'Skincare', 'address': '12 New Street, Birmingham'},
    {'store_name': 'The Body Shop London', 'country': 'UK', 'city': 'london', 'category': 'Skincare', 'address': '200 Regent Street, London'},  # Case variation
    {'store_name': 'Lush London', 'country': 'UK', 'city': 'London', 'category': 'Skincare', 'address': '29 Regent Street, London'},
    {'store_name': 'Space NK London', 'country': 'UK', 'city': 'London', 'category': 'beauty', 'address': '18-19 Floral Street, London'},  # Category variation
    {'store_name': 'Cult Beauty Store', 'country': 'UK', 'city': 'London', 'category': 'Skincare', 'address': '15 Carnaby Street, London'},
    {'store_name': 'Boots Edinburgh', 'country': 'UK', 'city': 'Edinburgh', 'category': 'Skincare', 'address': '101 Princes Street, Edinburgh'},
    {'store_name': 'Superdrug Glasgow', 'country': 'UK', 'city': 'Glasgow', 'category': 'Cosmetics', 'address': '67 Argyle Street, Glasgow'},
    {'store_name': '', 'country': 'UK', 'city': 'London', 'category': 'Test', 'address': 'Test'},  # Missing store name
    {'store_name': 'Sephora Paris', 'country': 'FR', 'city': 'Paris', 'category': 'Cosmetics', 'address': '70 Rue de Rivoli, Paris'},
    {'store_name': 'Marionnaud Paris', 'country': 'france', 'city': 'Paris', 'category': 'skin-care', 'address': '45 Champs-Élysées, Paris'},  # Country/category variations
]

def create_messy_csv(filename, data):
    """Create a CSV file with messy data."""
    filepath = Path(filename)
    
    if not data:
        return
    
    # Get all unique keys from all rows
    fieldnames = set()
    for row in data:
        fieldnames.update(row.keys())
    fieldnames = sorted(list(fieldnames))
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"Created {filename} with {len(data)} rows")

if __name__ == '__main__':
    print("Creating messy test data files...")
    create_messy_csv('products_messy.csv', messy_products)
    create_messy_csv('websites_messy.csv', messy_websites)
    create_messy_csv('stores_messy.csv', messy_stores)
    print("\nMessy test data files created!")
    print("You can test the enhanced script with these files by temporarily renaming them.")

