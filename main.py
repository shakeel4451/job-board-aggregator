import requests
from playwright.sync_api import sync_playwright
import pandas as pd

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
        master_job_list.append({
          "Job Title":job.get("title"),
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
          title=title_element.inner_text()
          company=company_element.inner_text().split("\n")[0].strip()
          link="https://www.python.org" + title_element.get_attribute("href")

          master_job_list.append({
            "Job Title": title,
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

