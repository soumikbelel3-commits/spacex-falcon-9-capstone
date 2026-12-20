"""Reference data collection workflow for the IBM SpaceX capstone."""
from pathlib import Path
import requests
import pandas as pd

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'data'; OUT.mkdir(exist_ok=True)
API='https://api.spacexdata.com/v4'

def get_json(path):
    response=requests.get(f'{API}/{path}',timeout=30)
    response.raise_for_status()
    return response.json()

def collect_falcon9_launches():
    launches=get_json('launches/past')
    rockets={r['id']:r for r in get_json('rockets')}
    pads={p['id']:p for p in get_json('launchpads')}
    payloads={p['id']:p for p in get_json('payloads')}
    rows=[]
    for launch in launches:
        rocket=rockets.get(launch.get('rocket'),{})
        if rocket.get('name')!='Falcon 9':
            continue
        pad=pads.get(launch.get('launchpad'),{})
        masses=[payloads.get(pid,{}).get('mass_kg') for pid in launch.get('payloads',[])]
        cores=launch.get('cores') or []
        rows.append({'FlightNumber':launch.get('flight_number'),'Date':launch.get('date_utc'),
          'LaunchSite':pad.get('name'),'PayloadMass':sum(x or 0 for x in masses),
          'Orbit':';'.join(sorted({payloads.get(pid,{}).get('orbit') or 'Unknown' for pid in launch.get('payloads',[])})),
          'LaunchSuccess':launch.get('success'),
          'LandingSuccess':all(c.get('landing_success') is True for c in cores if c.get('landing_attempt')) if any(c.get('landing_attempt') for c in cores) else None,
          'Latitude':pad.get('latitude'),'Longitude':pad.get('longitude')})
    out=pd.DataFrame(rows).sort_values('FlightNumber')
    out.to_csv(OUT/'spacex_api_falcon9.csv',index=False)
    return out

if __name__=='__main__':
    print(collect_falcon9_launches().tail())
