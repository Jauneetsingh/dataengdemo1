# Data Engineering Features - Approach 1

This document highlights the comprehensive data engineering capabilities built into Approach 1, demonstrating robust handling of messy, incomplete, and inconsistent real-world data.

## Overview

Approach 1 is designed with production-grade data engineering practices to handle the reality that real-world data is often:
- Incomplete (missing values)
- Inconsistent (different formats, case variations)
- Messy (extra whitespace, typos, encoding issues)
- Duplicated (same data appearing multiple times)

## Key Features

### 1. Data Cleaning & Normalization

#### Barcode Normalization
- Removes all non-digit characters (spaces, dashes, etc.)
- Validates barcode format (supports EAN-8, UPC-A, EAN-13)
- Handles barcodes with leading/trailing whitespace
- Example: `" 4005808210446 "` → `"4005808210446"`

#### Text Normalization
- Removes leading/trailing whitespace
- Normalizes multiple spaces to single space
- Preserves important capitalization for names
- Example: `"  Nivea Soft  "` → `"Nivea Soft"`

#### Country Normalization
- Maps country names to standard ISO codes
- Handles variations: "United Kingdom" → "UK", "france" → "FR"
- Case-insensitive matching
- Supports common aliases (e.g., "Great Britain" → "UK")

#### Category Normalization
- Standardizes category names
- Handles variations: "skin care" → "Skincare", "beauty" → "Cosmetics"
- Supports hyphenated and underscore variations

### 2. Data Validation

#### URL Validation
- Validates URL format using regex patterns
- Checks for proper protocol (http/https)
- Identifies invalid URLs and logs warnings
- Example: `"invalid-url"` → flagged as invalid

#### Barcode Validation
- Checks barcode length (8, 12, or 13 digits typical)
- Warns about unusual lengths
- Validates numeric format

#### Required Field Checking
- Identifies missing critical values
- Reports missing data in quality summary
- Continues processing with available data

### 3. Fuzzy Matching

#### Barcode Fuzzy Matching
- Finds products even with typos or partial matches
- Uses string similarity algorithms (Jaccard similarity)
- Falls back to fuzzy match if exact match fails
- Example: `"400580821044"` might match `"4005808210446"`

#### City Fuzzy Matching
- Matches cities with slight variations
- Handles case differences: "london" matches "London"
- Similarity threshold: 0.7 (70% similarity)
- Example: `"london"` matches `"London"` or `"LONDON"`

### 4. Duplicate Detection & Removal

#### Intelligent Duplicate Handling
- **Products**: Removes duplicate entries with same barcode
- **Websites**: Removes duplicate barcode+URL combinations
- **Stores**: Allows multiple stores with same name in different locations
- Tracks and reports number of duplicates removed

### 5. Encoding Detection

#### Multi-Encoding Support
- Automatically tries multiple encodings:
  - UTF-8 (most common)
  - Latin-1 (ISO-8859-1)
  - Windows-1252 (CP1252)
- Handles files with special characters
- Logs which encoding was successfully used

### 6. Error Handling

#### Graceful Degradation
- Continues processing if files are missing
- Handles malformed CSV rows
- Skips invalid data but processes valid data
- Comprehensive error logging

#### Exception Handling
- Catches and logs encoding errors
- Handles file not found errors
- Continues processing despite individual row errors

### 7. Data Quality Reporting

#### Comprehensive Metrics
- **Total rows processed**: All rows in file
- **Valid rows**: Rows that passed validation
- **Missing values**: Count of missing critical fields
- **Duplicates removed**: Number of duplicate entries
- **Normalizations applied**: Count of data transformations
- **Issues**: List of problems encountered

#### Logging
- Console output with summary statistics
- Detailed log file: `data_quality.log`
- Verbose mode (`--verbose`) for debugging
- Different log levels (INFO, WARNING, DEBUG, ERROR)

### 8. Relevance Scoring

#### Store Ranking
- Calculates relevance score for each store:
  - +10 points: Category matches product category
  - +5 points: Exact city match
  - +2 points: Fuzzy city match
- Sorts stores by relevance (highest first)
- Returns top 5 most relevant stores

### 9. Enhanced Confidence Calculation

#### Multi-Factor Confidence
- Considers multiple factors:
  - Product found (exact vs fuzzy match)
  - Number of websites found
  - Number of stores found
  - Category matches
- More nuanced than simple binary checks
- Provides High/Medium/Low confidence levels

## Example: Handling Messy Data

### Input Data Issues:
```csv
barcode,product_name,brand,category
 4005808210446 ,  Nivea Soft  ,NIVEA,skin care
4005808210453,Nivea Creme,nivea,Skincare
```

### After Processing:
- Barcodes normalized: `"4005808210446"`, `"4005808210453"`
- Product names cleaned: `"Nivea Soft"`, `"Nivea Creme"`
- Brands normalized: `"Nivea"`, `"Nivea"`
- Categories standardized: `"Skincare"`, `"Skincare"`

### Quality Report:
```
products.csv:
  Total rows processed: 2
  Valid rows: 2
  Missing values: 0
  Duplicates removed: 0
  Normalizations applied: 4
```

## Technical Implementation

### Design Patterns
- **Separation of Concerns**: Each function has a single responsibility
- **Data Classes**: Uses `@dataclass` for structured reporting
- **Type Hints**: Full type annotations for better code clarity
- **Logging**: Structured logging with different levels

### Performance Considerations
- Efficient duplicate detection using sets
- Early termination in matching loops
- Lazy evaluation where possible
- Minimal data copying

### Code Quality
- Comprehensive error handling
- Detailed docstrings
- Clear function names
- Modular design for easy testing

## Benefits

1. **Robustness**: Handles real-world data quality issues
2. **Reliability**: Continues working despite data problems
3. **Transparency**: Clear reporting of data quality issues
4. **Maintainability**: Well-structured, documented code
5. **Extensibility**: Easy to add new normalization rules

## Use Cases

This approach is ideal for:
- Production systems with unreliable data sources
- Legacy data migration projects
- Data integration from multiple sources
- ETL pipelines with quality checks
- Systems requiring data quality metrics

## Conclusion

Approach 1 demonstrates professional data engineering practices including:
- Comprehensive data cleaning
- Robust error handling
- Quality metrics and reporting
- Fuzzy matching for resilience
- Production-ready code structure

These features ensure the script works reliably even with messy, incomplete, or inconsistent data - a common reality in data engineering projects.

