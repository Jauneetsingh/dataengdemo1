#!/usr/bin/env python3
"""
Barcode Resolution Script - Wrapper
Allows easy switching between Approach 1 (CSV) and Approach 2 (External API)
"""

import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description='Resolve barcode to product, websites, and nearby stores',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Use Approach 1 (CSV-based, no API keys needed)
  python resolve_barcode.py --barcode 4005808210446 --country UK --city London --approach 1
  
  # Use Approach 2 (External API search)
  python resolve_barcode.py --barcode 4005808210446 --country UK --city London --approach 2 --api google
  
  # Default is Approach 1
  python resolve_barcode.py --barcode 4005808210446 --country UK --city London
        """
    )
    parser.add_argument('--barcode', required=True, help='Product barcode')
    parser.add_argument('--country', required=True, help='Country code (e.g., UK, US, FR)')
    parser.add_argument('--city', help='City name (optional)')
    parser.add_argument('--output', help='Output file path')
    parser.add_argument('--approach', type=int, choices=[1, 2], default=1,
                       help='Approach to use: 1=CSV-based, 2=External API (default: 1)')
    parser.add_argument('--api', choices=['google', 'yelp', 'overpass'],
                       help='API provider for Approach 2 (default: google)')
    
    args = parser.parse_args()
    
    # Determine which script to run
    if args.approach == 1:
        script_path = Path(__file__).parent / 'resolve_barcode_approach1.py'
        cmd = ['python3', str(script_path), '--barcode', args.barcode, '--country', args.country]
        if args.city:
            cmd.extend(['--city', args.city])
        if args.output:
            cmd.extend(['--output', args.output])
    else:  # approach == 2
        script_path = Path(__file__).parent / 'resolve_barcode_approach2.py'
        cmd = ['python3', str(script_path), '--barcode', args.barcode, '--country', args.country]
        if args.city:
            cmd.extend(['--city', args.city])
        if args.output:
            cmd.extend(['--output', args.output])
        if args.api:
            cmd.extend(['--api', args.api])
    
    # Run the selected script
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running script: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: Script not found: {script_path}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
