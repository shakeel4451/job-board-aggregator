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