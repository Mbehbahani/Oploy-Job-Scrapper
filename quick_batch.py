#!/usr/bin/env python3
"""
Quick Batch Scraper - Simple script to run batch mode automatically

INSTRUCTIONS:
1. Edit the CONFIGURATION section below
2. Run: python quick_batch.py
3. That's it! It will scrape all countries with safe delays

No command-line arguments needed - just edit this file and run it!
"""

import subprocess
import sys
from pathlib import Path

# ============================================================================
# CONFIGURATION - EDIT THESE SETTINGS
# ============================================================================

# Which countries to scrape?
# Option 1: All countries (recommended for comprehensive data)
SCRAPE_ALL_COUNTRIES = True

# Option 2: Specific countries (uncomment and edit if SCRAPE_ALL_COUNTRIES = False)
# SPECIFIC_COUNTRIES = ["Netherlands", "Germany", "UK"]

# How long to wait between countries? (in MINUTES)
# Recommended: 30-60 minutes to avoid LinkedIn blocking
DELAY_BETWEEN_COUNTRIES = 1

# ============================================================================
# AUTO-RUN - Don't edit below unless you know what you're doing
# ============================================================================

if __name__ == "__main__":
    # Build the command
    python_exe = sys.executable
    script = Path(__file__).parent / "run_netherlands_indeed_linkedin.py"
    
    cmd = [
        python_exe, 
        str(script), 
        "--batch", 
        "--delay", str(DELAY_BETWEEN_COUNTRIES)
    ]
    
    # Add countries if not scraping all
    if not SCRAPE_ALL_COUNTRIES:
        cmd.extend(["--countries", ",".join(SPECIFIC_COUNTRIES)])
        countries_list = ", ".join(SPECIFIC_COUNTRIES)
        num_countries = len(SPECIFIC_COUNTRIES)
    else:
        countries_list = "ALL 10 countries (Netherlands, USA, Canada, UK, Germany, Denmark, France, Austria, Australia, India)"
        num_countries = 2
    
    # Calculate estimated time
    total_minutes = (num_countries - 1) * DELAY_BETWEEN_COUNTRIES  # Delays between countries
    scraping_time = num_countries * 5  # ~5 minutes scraping per country
    total_time = total_minutes + scraping_time
    hours = total_time / 60
    
    # Show banner
    print("\n" + "=" * 70)
    print("🚀 AUTOMATIC BATCH JOB SCRAPER")
    print("=" * 70)
    print(f"\n📍 Countries: {countries_list}")
    print(f"⏱️  Delay between countries: {DELAY_BETWEEN_COUNTRIES} minutes")
    print(f"⏰ Estimated total time: {total_time} minutes (~{hours:.1f} hours)")
    print(f"💾 Results will be saved to: data/jobs.db")
    print("\n" + "=" * 70)
    print("\n✋ Press Ctrl+C anytime to stop (already-scraped data is saved)")
    print("\n🎯 Starting in 3 seconds...\n")
    
    import time
    time.sleep(3)
    
    try:
        # Run the scraper
        result = subprocess.run(cmd)
        
        if result.returncode == 0:
            print("\n" + "=" * 70)
            print("✅ BATCH SCRAPING COMPLETE!")
            print("=" * 70)
            print("\n📊 Next steps:")
            print("   1. Run: python export_to_csv.py")
            print("   2. Open the CSV file in: data/")
            print("=" * 70 + "\n")
        else:
            print(f"\n❌ Scraper exited with code {result.returncode}")
            
    except KeyboardInterrupt:
        print("\n\n" + "=" * 70)
        print("⚠️  SCRAPING INTERRUPTED")
        print("=" * 70)
        print("\n💾 Already scraped data has been saved to database")
        print("📊 Run 'python export_to_csv.py' to export partial results")
        print("=" * 70 + "\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
