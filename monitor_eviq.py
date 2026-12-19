import asyncio
import csv
import datetime
import os
from playwright.async_api import async_playwright

async def monitor_eviq_chargers():
    print("🚀 Starting EVIQ Riyadh charger monitoring check...")
    csv_file = "riyadh_charger_monitoring.csv"
    
    # Check if file exists to determine if we need to write headers
    file_exists = os.path.isfile(csv_file)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        try:
            print("Navigating to EVIQ locations...")
            await page.goto("https://eviq.sa/en/locations", wait_until="networkidle", timeout=60000)
            
            print("Clicking Riyadh filter...")
            # Click the Riyadh city filter
            await page.get_by_text("Riyadh", exact=True).click()
            
            # Wait for map/cards to update
            await page.wait_for_timeout(5000) 
            
            # Count "Live" indicators (Available or In Use)
            live_count = await page.get_by_text("Live").count()
            
            # Count total location cards (fallback to a generic container if class names change)
            total_locations = await page.locator("div[class*='location']").count()
            if total_locations == 0:
                # Fallback: count map markers if cards aren't detected
                total_locations = await page.locator("svg image, svg circle").count()
            
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Append to CSV
            with open(csv_file, mode='a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                if not file_exists:
                    writer.writerow(["Timestamp", "Riyadh_Locations_Found", "Live_Status_Count", "Notes"])
                writer.writerow([timestamp, total_locations, live_count, "Success"])
                
            print(f"✅ Logged: {total_locations} locations, {live_count} 'Live' status indicators.")
            
        except Exception as e:
            print(f"❌ Error during check: {e}")
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(csv_file, mode='a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                if not file_exists:
                    writer.writerow(["Timestamp", "Riyadh_Locations_Found", "Live_Status_Count", "Notes"])
                writer.writerow([timestamp, "Error", "Error", str(e)])
        
        await browser.close()
        print("🎉 Check complete!")

if __name__ == "__main__":
    asyncio.run(monitor_eviq_chargers())
