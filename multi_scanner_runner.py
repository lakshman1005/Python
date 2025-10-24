#!/usr/bin/env python3
"""
Multi-Scanner Runner for Chartink Scanner Analyzer.

This script processes multiple scanners from a single JSON configuration file,
allowing you to analyze all your scanners at once or select specific ones.
"""

import sys
import os
import json
import argparse
from datetime import datetime
from scanner_analyzer import ScannerAnalyzer, ScannerAnalyzerError, logger
from display_results_v2 import generate_scanner_html_page, generate_summary_html_page

try:
    import pytz
except ImportError:
    print("Error: pytz is not installed. Install it with: pip install pytz")
    sys.exit(1)


def load_multi_config(config_path):
    """
    Load multi-scanner configuration from JSON file.

    Args:
        config_path: Path to multi-scanner config file

    Returns:
        Dictionary with 'scans' list and 'settings'

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file is invalid
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in config file: {e}")

    # Validate required fields
    if 'scans' not in config:
        raise ValueError("Config file must contain 'scans' array")

    if not isinstance(config['scans'], list):
        raise ValueError("'scans' must be an array")

    if len(config['scans']) == 0:
        raise ValueError("'scans' array is empty")

    # Validate each scanner
    for idx, scan in enumerate(config['scans']):
        if 'name' not in scan:
            raise ValueError(f"Scanner at index {idx} missing 'name' field")
        if 'scan_clause' not in scan:
            raise ValueError(f"Scanner '{scan['name']}' missing 'scan_clause' field")

    return config


def run_scanner_analysis(scan_config, settings, output_base_dir):
    """
    Run analysis for a single scanner.

    Args:
        scan_config: Scanner configuration dict
        settings: Global settings dict
        output_base_dir: Base directory for output files

    Returns:
        Dictionary with analysis results
    """
    scanner_name = scan_config['name']
    scan_url = scan_config.get('url', 'https://chartink.com/screener/default')
    scan_clause = scan_config['scan_clause']
    min_days_back = scan_config.get('min_days_back', settings.get('min_days_back', 5))

    logger.info(f"\n{'='*70}")
    logger.info(f"Processing Scanner: {scanner_name}")
    logger.info(f"{'='*70}")

    print(f"\n{'='*70}")
    print(f"  📊 {scanner_name}")
    print(f"{'='*70}")
    print(f"Min days back: {min_days_back}")
    print(f"{'='*70}\n")

    result = {
        'scanner_name': scanner_name,
        'status': 'pending',
        'scan_date': None,
        'symbols_found': 0,
        'avg_return': None,
        'report_path': None,
        'error': None
    }

    try:
        # Create analyzer
        analyzer = ScannerAnalyzer(
            scan_condition={'scan_clause': scan_clause},
            scan_url=scan_url,
            min_days_back=min_days_back
        )

        # Extract scan results
        print("⏳ Extracting scan results...")
        if not analyzer.extract_scan_results():
            result['status'] = 'no_results'
            result['error'] = f"No scan results found at least {min_days_back} days back"
            print(f"⚠️  {result['error']}")
            return result

        print(f"✓ Found scan date: {analyzer.scan_date}")
        print(f"✓ Symbols found: {len(analyzer.symbols)}")

        result['scan_date'] = analyzer.scan_date
        result['symbols_found'] = len(analyzer.symbols)

        # Fetch price data
        print("\n⏳ Fetching price data...")
        if not analyzer.fetch_price_data():
            result['status'] = 'failed'
            result['error'] = "Failed to fetch price data"
            print(f"❌ {result['error']}")
            return result

        print(f"✓ Price data fetched successfully")

        # Generate HTML report
        print("\n⏳ Generating HTML report...")
        html_report = generate_scanner_html_page(analyzer, scanner_name=scanner_name)

        # Save report with scanner name in filename (no timestamp for consistent naming)
        safe_filename = scanner_name.lower().replace(' ', '_').replace('/', '_').replace('-', '_')
        output_filename = f"scanner_report_{safe_filename}.html"
        output_path = os.path.join(output_base_dir, output_filename)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_report)

        # Get consolidated return
        table_data = analyzer.get_table_data()
        consolidated = next((row for row in table_data if row['symbol'] == 'Consolidated'), None)
        avg_return = consolidated['cum_pct'] if consolidated and consolidated['cum_pct'] is not None else 0

        result['status'] = 'success'
        result['avg_return'] = avg_return
        result['report_path'] = output_path

        print(f"\n✅ Success!")
        print(f"   Report: {output_path}")
        print(f"   Avg Return: {avg_return:+.2f}%")

        return result

    except ScannerAnalyzerError as e:
        result['status'] = 'error'
        result['error'] = str(e)
        print(f"\n❌ Error: {e}")
        return result

    except Exception as e:
        result['status'] = 'error'
        result['error'] = f"Unexpected error: {e}"
        print(f"\n❌ Unexpected error: {e}")
        logger.exception("Unexpected error during analysis")
        return result


def print_summary(results):
    """
    Print summary of all scanner analyses.

    Args:
        results: List of result dictionaries
    """
    print(f"\n{'='*70}")
    print("  📊 MULTI-SCANNER ANALYSIS SUMMARY")
    print(f"{'='*70}\n")

    successful = [r for r in results if r['status'] == 'success']
    failed = [r for r in results if r['status'] == 'error']
    no_results = [r for r in results if r['status'] == 'no_results']

    print(f"Total Scanners: {len(results)}")
    print(f"  ✅ Successful: {len(successful)}")
    print(f"  ⚠️  No Results: {len(no_results)}")
    print(f"  ❌ Failed: {len(failed)}")

    if successful:
        print(f"\n{'='*70}")
        print("  📈 SUCCESSFUL SCANNERS (sorted by return)")
        print(f"{'='*70}")

        # Sort by average return (highest first)
        successful_sorted = sorted(successful, key=lambda x: x['avg_return'], reverse=True)

        for result in successful_sorted:
            return_color = "🟢" if result['avg_return'] >= 0 else "🔴"
            print(f"\n{return_color} {result['scanner_name']}")
            print(f"   Scan Date: {result['scan_date']}")
            print(f"   Symbols: {result['symbols_found']}")
            print(f"   Avg Return: {result['avg_return']:+.2f}%")
            print(f"   Report: {os.path.basename(result['report_path'])}")

    if no_results:
        print(f"\n{'='*70}")
        print("  ⚠️  SCANNERS WITH NO RESULTS")
        print(f"{'='*70}")
        for result in no_results:
            print(f"\n⚠️  {result['scanner_name']}")
            print(f"   Reason: {result['error']}")

    if failed:
        print(f"\n{'='*70}")
        print("  ❌ FAILED SCANNERS")
        print(f"{'='*70}")
        for result in failed:
            print(f"\n❌ {result['scanner_name']}")
            print(f"   Error: {result['error']}")

    print(f"\n{'='*70}\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Run multiple Chartink scanners from a single config file',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all scanners (uses default config: scan_config-multi.json)
  python multi_scanner_runner.py

  # Run specific scanners by name
  python multi_scanner_runner.py --scanners "ICT PO3 Bullish-DTH" "UAT BOT by AI"

  # Override min_days_back for all scanners
  python multi_scanner_runner.py --min-days-back 10

  # Use a different config file
  python multi_scanner_runner.py --config my_scanners.json

  # Custom output directory
  python multi_scanner_runner.py --output-dir ./reports

  # Verbose output with specific min_days_back
  python multi_scanner_runner.py --min-days-back 20 --verbose

  # List all available scanners
  python multi_scanner_runner.py --list
        """
    )

    parser.add_argument(
        '--config', '-c',
        type=str,
        default='scan_config-multi.json',
        help='Path to multi-scanner JSON configuration file (default: scan_config-multi.json)'
    )

    parser.add_argument(
        '--scanners', '-s',
        nargs='+',
        type=str,
        help='Run only specific scanners by name (default: run all)'
    )

    parser.add_argument(
        '--min-days-back', '-d',
        type=int,
        help='Override min_days_back for all scanners'
    )

    parser.add_argument(
        '--output-dir', '-o',
        type=str,
        help='Output directory for reports (default: ~/Downloads)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available scanners in config and exit'
    )

    args = parser.parse_args()

    # Configure logging
    if args.verbose:
        logger.setLevel('DEBUG')

    try:
        # Load configuration
        print(f"\n📂 Loading configuration from {args.config}...")
        config = load_multi_config(args.config)

        scans = config['scans']
        settings = config.get('settings', {})

        # List scanners if requested
        if args.list:
            print(f"\n{'='*70}")
            print(f"  Available Scanners ({len(scans)} total)")
            print(f"{'='*70}\n")
            for idx, scan in enumerate(scans, 1):
                print(f"{idx}. {scan['name']}")
                if 'description' in scan:
                    print(f"   {scan['description']}")
                print()
            return

        # Filter scanners if specific ones requested
        if args.scanners:
            scanner_names = set(args.scanners)
            scans = [s for s in scans if s['name'] in scanner_names]
            if not scans:
                print(f"❌ No scanners found matching: {', '.join(args.scanners)}")
                sys.exit(1)
            print(f"📊 Running {len(scans)} selected scanner(s)")
        else:
            print(f"📊 Running all {len(scans)} scanner(s)")

        # Override min_days_back if provided
        if args.min_days_back is not None:
            settings['min_days_back'] = args.min_days_back
            print(f"⚙️  Using min_days_back: {args.min_days_back}")

        # Determine output directory
        if args.output_dir:
            output_dir = os.path.expanduser(args.output_dir)
        else:
            output_dir_name = settings.get('output_directory', 'Downloads')
            output_dir = os.path.join(os.path.expanduser("~"), output_dir_name)

        os.makedirs(output_dir, exist_ok=True)
        print(f"📁 Output directory: {output_dir}\n")

        # Run each scanner
        results = []
        for idx, scan in enumerate(scans, 1):
            print(f"\n{'#'*70}")
            print(f"  Scanner {idx}/{len(scans)}")
            print(f"{'#'*70}")

            result = run_scanner_analysis(scan, settings, output_dir)
            results.append(result)

        # Print summary
        print_summary(results)

        # Save results summary to JSON (no timestamp for consistent naming)
        summary_json_path = os.path.join(output_dir, "multi_scanner_summary.json")

        summary_data = {
            'timestamp': datetime.now().isoformat(),
            'total_scanners': len(results),
            'successful': len([r for r in results if r['status'] == 'success']),
            'failed': len([r for r in results if r['status'] == 'error']),
            'no_results': len([r for r in results if r['status'] == 'no_results']),
            'results': results
        }

        with open(summary_json_path, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2)

        print(f"📄 JSON Summary saved to: {summary_json_path}")

        # Generate HTML summary using the new function
        try:
            # Prepare summary data for HTML generation (include ALL scanners)
            html_summary_data = []
            for idx, result in enumerate(results):
                scan_config = scans[idx]
                summary_item = {
                    'name': result['scanner_name'],
                    'description': scan_config.get('description', ''),
                    'status': result['status'],
                    'total_symbols': result.get('symbols_found', 0),
                    'overall_cum_pct': result.get('avg_return'),
                    'error': result.get('error')
                }

                # Add html_file only if successful
                if result['status'] == 'success' and result.get('report_path'):
                    summary_item['html_file'] = os.path.basename(result['report_path'])

                html_summary_data.append(summary_item)

            if html_summary_data:
                html_summary_path = os.path.join(output_dir, "multi_scanner_summary.html")
                scan_run_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
                html_content = generate_summary_html_page(html_summary_data, scan_run_date)

                with open(html_summary_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)

                print(f"📊 HTML Summary saved to: {html_summary_path}")
            else:
                print("⚠️  No scanners to generate HTML summary")
        except Exception as e:
            print(f"⚠️  Failed to generate HTML summary: {e}")
            logger.exception("HTML summary generation failed")

        print()

        # Exit code based on results
        if all(r['status'] == 'success' for r in results):
            sys.exit(0)
        elif any(r['status'] == 'success' for r in results):
            sys.exit(0)  # Partial success
        else:
            sys.exit(1)  # All failed

    except FileNotFoundError as e:
        print(f"\n❌ File not found: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        logger.exception("Unexpected error occurred")
        sys.exit(1)


if __name__ == '__main__':
    main()
