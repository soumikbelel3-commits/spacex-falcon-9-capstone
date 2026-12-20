"""Scrape the public Falcon 9 launch history table for independent cross-checks."""
from pathlib import Path
from io import StringIO
from datetime import datetime, timezone
import requests
import pandas as pd

ROOT=Path(__file__).resolve().parent
URL='https://en.wikipedia.org/wiki/List_of_Falcon_9_and_Falcon_Heavy_launches'
response=requests.get(URL,headers={'User-Agent':'Mozilla/5.0 (compatible; SpaceXCapstone/1.0; educational research)'},timeout=30)
response.raise_for_status()
tables=pd.read_html(StringIO(response.text),match='Payload')
frames=[]
for table in tables:
    table=table.copy()
    table.columns=[' '.join(map(str,c)).strip() if isinstance(c,tuple) else str(c).strip() for c in table.columns]
    if any('Launch' in c or 'Date' in c for c in table.columns):
        table['source_url']=URL
        table['retrieved_utc']=datetime.now(timezone.utc).isoformat(timespec='seconds')
        frames.append(table)
if not frames:
    raise RuntimeError('No Falcon launch tables matched the expected headers')
scraped=pd.concat(frames,ignore_index=True)
api=pd.read_csv(ROOT/'data'/'dataset_part_1.csv')
date_cols=[c for c in scraped.columns if 'date' in c.lower() or 'launch' in c.lower()]
if date_cols:
    scraped['_date_key']=pd.to_datetime(scraped[date_cols[0]].astype(str).str.extract(r'(\d{4}-\d{2}-\d{2})')[0],errors='coerce').dt.strftime('%Y-%m-%d')
    api['_date_key']=pd.to_datetime(api['Date'],errors='coerce').dt.strftime('%Y-%m-%d')
    scraped['course_api_date_match']=scraped['_date_key'].isin(api['_date_key'])
scraped.to_csv(ROOT/'data'/'wikipedia_launch_history.csv',index=False)
print(f'Saved {len(scraped)} scraped rows from {URL}')
print(f'Columns: {list(scraped.columns)}')
