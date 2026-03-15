import requests
from playwright.sync_api import sync_playwright
import pandas as pd
import re

import re

# ==========================================
# DATA CLEANING HELPER FUNCTION
# ==========================================
def clean_job_title(title):
    if not title:
        return "Unknown Title"
    
    # 1. Regex to remove (m/w/d), (f/m/d), (w/m/x), etc.
    # It looks for parenthesis containing any combination of m, w, f, d, x, and slashes.
    clean_title = re.sub(r'\s*\([mwfdx/]+\)', '', title, flags=re.IGNORECASE)
    
    # 2. Strip extra spaces
    clean_title = clean_title.strip()
    
    # 3. Truncate if it's still ridiculously long (keep it under 45 characters)
    if len(clean_title) > 45:
        clean_title = clean_title[:42] + "..."
        
    return clean_title

master_job_list=[]

# ==========================================
# SOURCE 1: The API Extraction (Arbeitnow)
# ==========================================

def fetch_jobs_api():
  print("📡 [Source 1] Connecting to Arbeitnow API...")
  url="https://www.arbeitnow.com/api/job-board-api"
  
  try:
    response=requests.get(url,timeout=10)
    if response.status_code==200:
      data=response.json().get("data",[])

      for job in data[:20]:
        raw_title=job.get("title")
        master_job_list.append({
          "Job Title":clean_job_title(raw_title),
          "Company":job.get("company_name"),
          "Source":"Arbeitnow (API)",
          "Application Link":job.get("url")
        })
      print(f"✅ Harvested 20 jobs via API.")
    else:
      print(f"⚠️ API Error: Status {response.status_code}")
  except Exception as e:
    print(f"❌ API Connection Failed: {e}")

# ==========================================
# SOURCE 2: The HTML Scraping (Python.org)
# ==========================================

def fetch_jobs_html():
  print("🌐 [Source 2] Launching Playwright for Python.org Jobs...")

  try:
    with sync_playwright() as p:
      browser=p.chromium.launch(headless=True)
      page=browser.new_page()

      # Route to block images
      page.route("**/*.{png,jpg,jpeg,svg}", lambda route: route.abort())

      page.goto("https://www.python.org/jobs/")
      page.wait_for_selector(".list-recent-jobs",timeout=15000)
      job_cards = page.locator(".list-recent-jobs li").all()
      count=0
      for card in job_cards:
        if count>=20:
          break

        title_element=card.locator("h2 a:not([title])")
        company_element=card.locator(".listing-company-name")

        if title_element.count()>0 and company_element.count()>0:
          raw_title=title_element.inner_text()
          company=company_element.inner_text().split("\n")[0].strip()
          link="https://www.python.org" + title_element.get_attribute("href")

          master_job_list.append({
            "Job Title": clean_job_title(raw_title),
            "Company": company,
            "Source": "Python.org (HTML)",
            "Application Link": link
          })
          count+=1

      print(f"✅ Harvested {count} jobs via HTML Scraper.")
      browser.close()

  except Exception as e:
    print(f"❌ HTML Scraping Failed: {e}")

# ==========================================
# MAIN EXECUTION: Run the Aggregator
# ==========================================

def run_aggregator():
  print("🚀 STARTING MULTI-SOURCE JOB AGGREGATOR...\n")

  fetch_jobs_api()
  fetch_jobs_html()

  if master_job_list:
    df=pd.DataFrame(master_job_list)
    filename="Aggregated_Tech_Jobs.xlsx"
    df.to_excel(filename,index=False)
    print(f"\n📊 AGGREGATION COMPLETE! {len(df)} total jobs saved to {filename}")
  else:
    print("\n❌ No jobs were harvested from any source.")

if __name__=="__main__":
  run_aggregator()

