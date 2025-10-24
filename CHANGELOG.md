# Changelog

All notable changes to the Chartink Scanner Analyzer project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [2.0.0] - 2025-10-24

### 🎉 Major Release - HTML Report Enhancements & Multi-Scanner Support

This release includes significant improvements to HTML reports, multi-scanner functionality, and data accuracy.

### Added

#### Multi-Scanner Support
- ✨ **Multi-scanner runner** (`multi_scanner_runner.py`) to process multiple scanners from a single configuration file
- ✨ **Multi-scanner summary dashboard** showing all scanner results in one place
- ✨ **Scanner filtering** - run specific scanners by name with `--scanners` flag
- ✨ **Scanner listing** - view all available scanners with `--list` flag
- ✨ **Per-scanner configuration** - override `min_days_back` for individual scanners
- ✨ **Scan run date display** in summary page with IST timestamp
- ✨ **Status column** in summary showing ✓ Success, ⚠ No Data, or ✗ Failed
- ✨ **Failed/no data scanners** now appear in summary with error messages

#### HTML Report Features
- ✨ **Daily % changes** - Each date column now shows day-to-day percentage change
- ✨ **Cumulative column** - Final column shows overall return from scan date
- ✨ **TradingView integration** - Click any symbol to open chart in TradingView
- ✨ **Symbol selection system** - Checkboxes for each symbol with "Select All" option
- ✨ **Copy to clipboard** - Button to copy selected symbols as comma-separated list for TradingView watchlists
- ✨ **Professional styling** - Modern, responsive design with color-coded returns
- ✨ **Centered alignment** - Date headers and data columns now properly aligned
- ✨ **Scanner descriptions** - Display scanner descriptions in summary table

#### File Management
- ✨ **Consistent filenames** - Removed timestamps to avoid directory clutter
- ✨ **Fixed naming** - `scanner_report_<name>.html` and `multi_scanner_summary.html`
- ✨ **Overwrite mode** - Running again simply updates existing files

#### Core Functionality
- ✨ **Dual percentage calculations** - Track both daily and cumulative returns
- ✨ **get_consolidated_cum_pct()** method for average return calculations
- ✨ **Enhanced HTML generation** in `display_results_v2.py` module

### Changed

#### Percentage Calculations
- 🔄 **Fixed daily % calculation** - Now calculates true day-over-day changes
- 🔄 **Separate tracking** - `daily_pct` for daily changes, `cum_pct` for cumulative
- 🔄 **Accurate reporting** - First column shows closing price, middle columns show daily %, last column shows cumulative %

#### HTML Reports
- 🔄 **Improved table layout** - Better column organization and spacing
- 🔄 **Enhanced sortable** - Improved sort functionality respecting data types
- 🔄 **Better color coding** - Consistent green/red for positive/negative returns
- 🔄 **Consolidated row** - Always appears at bottom regardless of sorting

#### Configuration
- 🔄 **Multi-scanner config format** - New `scan_config-multi.json` structure with `scans` array
- 🔄 **Global settings** - Settings section for shared configuration
- 🔄 **Scanner metadata** - Added `name` and `description` fields

### Fixed

- 🐛 **Date selection logic** - Now selects closest trading date to `min_days_back`
- 🐛 **CSRF handling** - Improved session management for Chartink API
- 🐛 **Daily vs cumulative** - Fixed confusion between daily and cumulative percentages
- 🐛 **Timezone consistency** - Ensured IST timezone throughout the application
- 🐛 **Import errors** - Fixed module import issues in multi-scanner runner
- 🐛 **Method compatibility** - Added missing `get_consolidated_cum_pct()` method

### Technical Changes

#### scanner_analyzer.py
- Modified `fetch_price_data()` to calculate both `daily_pct` and `cum_pct`
- Updated `get_table_data()` to use correct percentage fields
- Added `get_consolidated_cum_pct()` method for summary calculations
- Improved progress tracking with symbol counts

#### display_results_v2.py
- Complete rewrite of `generate_summary_html_page()` with:
  - Scan run date parameter
  - Status column support
  - Failed/no-data scanner display
  - Enhanced styling and interactivity
- Complete rewrite of `generate_scanner_html_page()` with:
  - Checkbox column for symbol selection
  - TradingView links for each symbol
  - Copy button functionality
  - Daily percentage columns
  - Cumulative percentage in final column
  - Professional styling

#### multi_scanner_runner.py
- Updated to use `display_results_v2.py` functions
- Fixed filename generation (removed timestamps)
- Enhanced summary generation to include all scanners
- Added description extraction from config
- Improved error handling and reporting

## [1.0.0] - 2025-10-22

### Initial Production Release

### Added

- ✨ Core scanner analysis functionality
- ✨ Chartink backtest API integration
- ✨ Yahoo Finance price data fetching
- ✨ IST timezone handling throughout
- ✨ HTML report generation
- ✨ JSON configuration support
- ✨ Command-line interface
- ✨ Error handling and retry logic
- ✨ Comprehensive logging
- ✨ Test suite with unit tests

### Core Features

- Extract scan results from Chartink with CSRF token handling
- Fetch historical price data from Yahoo Finance
- Calculate percentage changes from scan date
- Generate beautiful HTML reports with sortable columns
- Support for configurable `min_days_back` parameter
- Proper handling of trading days vs calendar days

### Files

- `scanner_analyzer.py` - Main analyzer class
- `display_results.py` - CLI and HTML generation
- `scan_config.json` - Configuration template
- `requirements.txt` - Python dependencies
- `README.md` - Documentation

## [0.1.0] - Initial Development

### Features

- Basic Chartink scanner data extraction
- Simple percentage calculation
- Basic HTML output
- Hardcoded configuration

---

## Version History Summary

- **v2.0.0** (2025-10-24): Major enhancements with multi-scanner support, TradingView integration, daily % changes, and professional HTML reports
- **v1.0.0** (2025-10-22): Initial production release with core functionality
- **v0.1.0**: Initial development version

## Upgrade Notes

### From 1.x to 2.0

1. **Configuration Format Changes:**
   - Single scanner configs remain compatible
   - New multi-scanner format available in `scan_config-multi.json`
   - Add `name` and `description` fields for better display

2. **HTML Output Changes:**
   - Output files now have consistent names (no timestamps)
   - Old timestamped files will remain until manually deleted
   - Daily % changes are now accurate day-over-day calculations
   - Last column shows cumulative % from scan date

3. **New Features:**
   - Use `multi_scanner_runner.py` for running multiple scanners
   - Use symbol selection and copy feature for TradingView watchlists
   - Click symbols to open TradingView charts directly

4. **Breaking Changes:**
   - None - all existing configurations and scripts remain compatible
   - New HTML format is automatically applied to all reports

## Future Roadmap

### Planned Features

- 📋 Export to CSV/Excel formats
- 📊 Historical performance tracking over time
- 🔔 Email/notification system for scheduled runs
- 💾 Database storage for results
- 🌐 Support for BSE and other exchanges
- ⚡ Caching layer for API responses
- 📱 Mobile-responsive summary dashboard
- 📈 Performance charts and visualizations

### Under Consideration

- Integration with other charting platforms
- Real-time scanner monitoring
- Alert system for scanner triggers
- Portfolio tracking based on scanner picks
- Backtesting strategy builder
- API endpoints for integration

---

**Legend:**
- ✨ New feature
- 🔄 Changed/improved
- 🐛 Bug fix
- 🗑️ Removed/deprecated
- ⚠️ Warning/important notice
