# IBM Applied Data Science Capstone: Falcon 9 Landing Analysis

This project answers the capstone presentation rubric with a historical analysis of 90 Falcon 9 launches from 2010-06-04 through 2020-11-05. It includes API collection and Wikipedia scraping examples, data preparation, SQLite queries, EDA charts, a Folium map, a Plotly Dash app, model selection, and a 20-slide PDF presentation. The Folium evidence also uses the course's 56-record geographic launch file so each launch can be displayed at its pad with success/failure coloring.

## Key result

60 of 90 first-stage landing labels are successful (66.7%). Logistic regression and SVM each reach 77.8% accuracy on the same 18-launch held-out set. Logistic regression has the better F1 of the tied models (0.846). This small historical test set is educational evidence, not a current launch reliability estimate.

## Files

- `Data_Science_Capstone_Project_Report.pdf` - slide-format final presentation
- `data/dataset_part_1.csv` - API-derived launch attributes used in the course
- `data/dataset_part_2.csv` - binary landing target added to the 90-launch table
- `data/dataset_part_3.csv` - encoded model matrix from the course workflow
- `data/spacex_launch_geo.csv` - course geographic file used for launch markers and proximity analysis
- `data/API_call_spacex_api.json` - raw API response snapshot
- `data/wikipedia_launch_history.csv` - scraped, source-tagged launch tables and date-match flag
- `data/spacex.sqlite` - SQLite `launches` table and result queries
- `analyze.py` - charts, SQL results, tuning and evaluation
- `collect_data.py` - SpaceX API collection workflow
- `scrape_wikipedia.py` - Wikipedia launch-history scrape and date cross-check
- `create_map.py` - Folium map with launch-level outcome clusters and selected point-distance layers
- `make_folium_evidence.py` - static launch outcome and proximity charts used in the PDF
- `dash_app.py` - Plotly Dash filtered dashboard
- `build_slides.py` - PDF presentation source
- `assets/` - charts and interactive map HTML

## Reproduce

```bash
python -m pip install -r requirements.txt
python analyze.py
python scrape_wikipedia.py
python create_map.py
python dash_app.py
python build_slides.py
```

Open `assets/launch_site_map.html` in a browser for the Folium map. Run `dash_app.py` and open the local Dash address printed in the terminal. `collect_data.py` calls SpaceX API v4 live endpoints; the included CSV and JSON files are the fixed IBM Skills Network course snapshot used for the reported 2010-2020 results.

## Sources

- IBM Skills Network datasets: `https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/`
- SpaceX API v4 documentation: `https://docs.spacexdata.com/`
- Wikipedia launch history: `https://en.wikipedia.org/wiki/List_of_Falcon_9_and_Falcon_Heavy_launches`
- IBM capstone submission overview: `https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/labs/module_5/Submission_Overview_and_Instructions.pdf`

## GitHub submission

GitHub repository: https://github.com/soumikbelel3-commits/spacex-falcon-9-capstone. The presentation links this repository in its methodology slide footers and conclusion.

## Folium proximity method

The selected coastline, railway, highway and city points follow the published [IBM Folium lab](https://sentinel-1.github.io/IBM-Applied-Data-Science-Capstone/Interactive%20Visual%20Analytics%20with%20Folium%20lab/). Distances use the Haversine formula and are approximate straight-line distances from each launch pad to those manually selected map points. The interactive map keeps exact pad/record coordinates, clusters records, and displays each proximity category as an optional layer.
