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
    with sync_playwright as p:
      
  except:
    print