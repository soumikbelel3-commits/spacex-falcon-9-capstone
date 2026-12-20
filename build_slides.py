"""Create the requested slide-format PDF from local analysis outputs."""
from pathlib import Path
import json, math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).resolve().parent
AS=ROOT/'assets'
OUT=ROOT/'Data_Science_Capstone_Project_Report.pdf'
REPO_URL='https://github.com/soumikbelel3-commits/spacex-falcon-9-capstone'
S=json.loads((ROOT/'analysis_results.json').read_text(encoding='utf-8'))
W,H=960,540
NAVY=HexColor('#12263A'); BLUE=HexColor('#1C4463'); TEAL=HexColor('#1B9AAA'); GOLD=HexColor('#F0A35E')
INK=HexColor('#1E2935'); MUTED=HexColor('#667787'); PALE=HexColor('#F3F7FA'); LINE=HexColor('#D9E3EA')
styles={
 'body':ParagraphStyle('body',fontName='Helvetica',fontSize=13,leading=18,textColor=INK),
 'small':ParagraphStyle('small',fontName='Helvetica',fontSize=10,leading=13,textColor=INK),
 'tiny':ParagraphStyle('tiny',fontName='Helvetica',fontSize=8.2,leading=10,textColor=MUTED),
 'white':ParagraphStyle('white',fontName='Helvetica',fontSize=12,leading=16,textColor=white),
 'bold':ParagraphStyle('bold',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=NAVY),
}
c=canvas.Canvas(str(OUT),pagesize=(W,H),pageCompression=1)
c.setTitle('Data Science Capstone Project Report - Falcon 9 Landing Analysis')
c.setAuthor('IBM Applied Data Science Capstone project')
slide_no=0

def para(text,x,top,w,style='body'):
    p=Paragraph(text,styles[style]); _,h=p.wrap(w,400); p.drawOn(c,x,top-h); return h
def bg(section,title,source):
    global slide_no
    slide_no+=1
    c.setFillColor(PALE); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(NAVY); c.rect(0,0,17,H,fill=1,stroke=0)
    c.setFillColor(TEAL); c.rect(17,H-12,W-17,12,fill=1,stroke=0)
    c.setFont('Helvetica-Bold',9); c.setFillColor(TEAL); c.drawString(54,H-35,section.upper())
    c.setFont('Helvetica-Bold',25); c.setFillColor(NAVY); c.drawString(54,H-68,title)
    c.setStrokeColor(LINE); c.line(54,H-82,W-52,H-82)
    c.setFont('Helvetica',7.2); c.setFillColor(MUTED); c.drawString(54,18,source)
    c.setFont('Helvetica',7.2); c.setFillColor(TEAL); c.drawRightString(W-72,31,'GitHub: github.com/soumikbelel3-commits/spacex-falcon-9-capstone')
    c.linkURL(REPO_URL,(575,26,890,42),relative=0)
    if 'IBM Folium lab' in source:
        c.linkURL('https://sentinel-1.github.io/IBM-Applied-Data-Science-Capstone/Interactive%20Visual%20Analytics%20with%20Folium%20lab/',(52,14,690,28),relative=0,thousands=0)
    c.drawRightString(W-52,18,f'{slide_no:02d}')
def end(): c.showPage()
def card(x,y,w,h,label,value,sub=''):
    c.setFillColor(white); c.roundRect(x,y,w,h,10,fill=1,stroke=0)
    c.setFillColor(TEAL); c.roundRect(x,y+h-7,w,7,3,fill=1,stroke=0)
    c.setFont('Helvetica-Bold',10); c.setFillColor(MUTED); c.drawString(x+15,y+h-30,label.upper())
    c.setFont('Helvetica-Bold',25); c.setFillColor(NAVY); c.drawString(x+15,y+h-62,value)
    if sub: para(sub,x+15,y+27,w-30,'small')
def image(name,x,y,w,h): c.drawImage(ImageReader(str(AS/name)),x,y,width=w,height=h,mask='auto',preserveAspectRatio=True,anchor='c')
def bullet(txt,x,top,w):
    c.setFillColor(GOLD); c.circle(x+4,top-7,4,fill=1,stroke=0)
    return para(txt,x+17,top,w-17,'body')
def box(x,y,w,h,title,body,fill=white):
    c.setFillColor(fill); c.roundRect(x,y,w,h,9,fill=1,stroke=0)
    c.setFont('Helvetica-Bold',12); c.setFillColor(NAVY); c.drawString(x+14,y+h-23,title)
    para(body,x+14,y+h-33,w-28,'small')
def table(data,x,y,widths,rowh=28,header=True,fs=10):
    total=sum(widths); yy=y
    for ri,row in enumerate(data):
        c.setFillColor(NAVY if header and ri==0 else (white if ri%2 else HexColor('#EAF0F4')))
        c.rect(x,yy-rowh,total,rowh,fill=1,stroke=0)
        c.setStrokeColor(LINE); c.rect(x,yy-rowh,total,rowh,fill=0,stroke=1)
        xx=x
        for val,w in zip(row,widths):
            c.setFillColor(white if header and ri==0 else INK)
            c.setFont('Helvetica-Bold' if header and ri==0 else 'Helvetica',fs)
            s=str(val)
            while stringWidth(s,'Helvetica-Bold' if header and ri==0 else 'Helvetica',fs)>w-12 and len(s)>4: s=s[:-4]+'...'
            c.drawString(xx+7,yy-rowh+rowh/2-fs*.34,s); xx+=w
        yy-=rowh
    return yy
def flow(items,y=300):
    gap=18; x0=55; total=W-110; w=(total-gap*(len(items)-1))/len(items); h=118
    for i,(head,body) in enumerate(items):
        x=x0+i*(w+gap); box(x,y,w,h,head,body)
        if i<len(items)-1:
            c.setStrokeColor(TEAL); c.setLineWidth(2); c.line(x+w+3,y+h/2,x+w+gap-7,y+h/2)
            c.setFillColor(TEAL); c.wedge(x+w+gap-10,y+h/2-5,x+w+gap,y+h/2+5,0,360,fill=1,stroke=0)

# 1 Cover
slide_no=1
c.setFillColor(NAVY); c.rect(0,0,W,H,fill=1,stroke=0)
c.setFillColor(TEAL); c.rect(0,0,20,H,fill=1,stroke=0)
c.setFillColor(GOLD); c.circle(794,352,83,fill=1,stroke=0); c.setFillColor(NAVY); c.circle(794,352,59,fill=1,stroke=0)
c.setStrokeColor(HexColor('#46728A')); c.setLineWidth(1.3)
for i in range(5): c.arc(674+i*13,260+i*13,915-i*13,443-i*13,18,150)
c.setFillColor(TEAL); c.setFont('Helvetica-Bold',11); c.drawString(64,450,'IBM APPLIED DATA SCIENCE CAPSTONE')
c.setFillColor(white); c.setFont('Helvetica-Bold',33); c.drawString(64,384,'Winning the Space Race')
c.drawString(64,343,'with Data Science')
c.setFont('Helvetica',16); c.setFillColor(HexColor('#D2E2EC')); c.drawString(64,296,'Falcon 9 first-stage landing analysis')
c.setFillColor(GOLD); c.rect(64,264,280,4,fill=1,stroke=0)
para(f"Historical sample: {S['n_launches']} Falcon 9 launches | {S['date_start']} to {S['date_end']} | landing success {S['landing_rate']:.1%}",64,234,600,'white')
c.setFont('Helvetica',9); c.setFillColor(HexColor('#C2D2DC')); c.drawString(64,48,'Source data: IBM Skills Network course datasets, SpaceX API snapshot, Wikipedia launch history')
c.drawString(64,31,'Source and reproducible files: github.com/soumikbelel3-commits/spacex-falcon-9-capstone')
c.linkURL(REPO_URL,(64,26,490,42),relative=0)
c.drawRightString(W-50,31,'01'); end()

# 2 Exec summary
bg('Project overview','Executive summary','Sources: IBM Skills Network Falcon 9 course dataset (90 launches); model evaluation from reproducible local run.')
card(55,326,250,106,'Launch records',str(S['n_launches']),f"{S['date_start']} to {S['date_end']}")
card(328,326,250,106,'Successful landings',f"{S['landing_successes']} / {S['n_launches']}",f"Overall first-stage landing rate: {S['landing_rate']:.1%}")
card(601,326,304,106,'Best held-out model','Logistic regression','77.8% accuracy; 14 of 18 test cases correct')
box(55,115,850,180,'What the evidence says','<b>Landing history improved with experience:</b> yearly success rose from 0% in the first recorded recovery attempts to 84% in 2020. <b>Site and mission matter:</b> KSC LC 39A and VAFB SLC 4E show higher observed landing rates than CCAFS SLC 40 in this sample. <b>Prediction remains uncertain:</b> the 18-launch test set is small, and 3 unsuccessful landings were misclassified as successes.')
end()

# 3 Introduction
bg('Context','Introduction','Source: IBM Skills Network Capstone project brief and dataset documentation.')
box(55,300,400,130,'Business question','A launch customer comparing bids wants to understand whether a Falcon 9 first stage is likely to land and be reused. Lower recovery costs can support a lower launch price.')
box(480,300,425,130,'Analytical question','Can flight history, payload, orbit, launch site and booster hardware indicators predict the course dataset landing label? Which operational patterns stand out?')
para('<b>Unit of analysis:</b> one Falcon 9 launch record. <b>Target:</b> Class = 1 when the first stage landing outcome is successful; Class = 0 otherwise. <b>Scope:</b> 90 launches through November 2020. The dataset is historical and small, so results describe this sample rather than current SpaceX performance.',55,255,850)
box(55,88,850,86,'Why a landing proxy','A successful first-stage recovery is a measurable proxy for reusability and launch cost advantage. It is not the same as a successful orbital mission: the payload can reach orbit even when booster recovery fails.')
end()

# 4 API collection
bg('Data collection','SpaceX API collection','Source: r/SpaceX API v4 documentation: https://docs.spacexdata.com/ | https://api.spacexdata.com/v4')
flow([('Launches','GET /v4/launches/past<br/>flight number, date, rocket, payload IDs, launchpad, core outcomes'),('Reference tables','GET /v4/rockets<br/>GET /v4/launchpads<br/>GET /v4/payloads'),('Join records','Match IDs from launches to rocket, launchpad and payload tables; sum payload mass'),('Falcon 9 analysis','Filter rocket name = Falcon 9; retain launch site, orbit, payload, booster and landing fields')],y=290)
box(55,105,850,120,'API collection logic','<b>Request → resolve IDs → normalize → filter → save.</b> The raw endpoint response is nested JSON. Flatten launch, core, payload and pad fields into one row per launch; retain source flight ID and date for audit. The course snapshot holds 107 launch API records, from which 90 Falcon 9 analysis rows are used.')
end()

# 5 web scraping
bg('Data collection','Wikipedia launch-history scrape','Source: https://en.wikipedia.org/wiki/List_of_Falcon_9_and_Falcon_Heavy_launches')
flow([('Fetch page','GET the public Falcon 9 and Falcon Heavy launch-history page'),('Parse tables','pandas.read_html locates launch tables and reads headers / rows'),('Clean fields','Flatten multi-row headers; preserve date, mission, site and payload fields'),('Cross-check','Match flight/date records to API extract; flag unmatched records and conflicting payload values')],y=295)
para('The scrape provides an independently maintained mission-history cross-check. The API fields remain the analysis source of record; Wikipedia adds launch-table context and helps spot gaps.',55,240,850)
box(55,105,850,87,'Reproducibility','The included scraper writes a source-tagged CSV and records the Wikipedia page URL in each output row. The capstone sample is the IBM-provided course dataset (90 Falcon 9 launches), not a live refresh of today’s manifest.')
end()

# 6 wrangling
bg('Data preparation','Data wrangling methodology','Source: IBM Skills Network dataset_part_1.csv and dataset_part_2.csv; project implementation: spacex_capstone/analyze.py')
box(55,305,268,127,'1 | Filter and label','Keep Falcon 9 launches. Create binary landing label: successful recovery = 1; unsuccessful or no successful recovery = 0.')
box(346,305,268,127,'2 | Missing values','26 of 90 records (28.9%) have no LandingPad value. Preserve “no pad recorded” as a category / absent recovery site. Do not invent a pad.')
box(637,305,268,127,'3 | Encode features','One-hot encode orbit, site, landing pad and booster serial. Scale numeric fields inside a training pipeline for model comparison.')
table([['Check','Result'],['Rows used','90'],['Launch sites','3'],['Landing labels','60 positive / 30 negative'],['Target nulls','0'],['Payload mass','0 missing in analysis table']],55,220,[240,610],27,fs=10)
para('Feature table includes flight number, payload mass, flight count, block, reuse count, orbit, site, landing pad, booster serial, grid fins, reuse and legs. Split is stratified so both labels appear in the test set.',55,62,850,'small')
end()

# 7 EDA method
bg('Exploratory analysis','EDA with data visualization','Source: IBM Skills Network dataset_part_2.csv; plots generated from 90 course observations.')
box(55,300,400,130,'Questions explored','How did launch cadence change over time? Which sites and orbits show higher observed landing rates? Does payload mass separate landing outcomes? How concentrated are site launches?')
box(480,300,425,130,'Visual forms and purpose','Yearly bar + success line: cadence and landing progress. Site/orbit bars: compare outcome proportions. Payload scatter: show overlap and outliers across mission weights. Each plot keeps sample counts visible.')
para('EDA guides the predictive features and makes group-size limits visible. Rates for small orbit groups are descriptive, not stable rankings; raw counts accompany percentages.',55,245,850)
end()

# 8 trend
bg('EDA results','Launch cadence and landing progress','Source: IBM Skills Network course data; date and Class grouped by calendar year.')
image('launches_by_year.png',75,130,790,290)
box(55,64,850,48,'Finding','Launch volume increased overall; recovery success moved from early failed attempts to a majority by 2016 and exceeded 80% in 2017, 2019 and 2020.')
end()

# 9 site
bg('EDA results','Landing outcomes differ by launch site','Source: IBM Skills Network course data; site rate = successful first-stage landings / launches.')
image('site_success.png',65,126,600,280)
table([['Launch site','Launches','Successful landings','Observed rate'],['KSC LC 39A','22','17','77.3%'],['VAFB SLC 4E','13','10','76.9%'],['CCAFS SLC 40','55','33','60.0%']],670,378,[125,62,126,100],32,fs=9)
para('These are unadjusted group rates. Site is correlated with mission mix, so the chart does not show that a site causes better recovery.',670,218,225,'small')
end()

# 10 payload
bg('EDA results','Payload mass alone does not separate outcomes','Source: IBM Skills Network course data; Class is first-stage landing success.')
image('payload_scatter.png',60,115,665,300)
box(745,300,160,125,'Payload range',f"0 to {S['payload_max_kg']:,.0f} kg<br/>Median: {S['payload_median_kg']:,.0f} kg")
box(745,145,160,125,'Pattern','Overlap<br/><font size="9">Successful and unsuccessful recovery points occur at similar payload levels; other features matter.</font>')
end()

# 11 orbit
bg('EDA results','Orbit type is associated with landing rate','Source: IBM Skills Network course data; only orbit groups with at least 3 launches shown.')
image('orbit_success.png',70,120,650,300)
box(745,295,160,130,'Highest shown','SSO: 100%<br/><font size="9">5 launches; small sample</font>')
box(745,135,160,130,'Lowest shown','GTO: 51.9%<br/><font size="9">27 launches; largest orbit group</font>')
end()

# 12 SQL methodology
bg('SQL analysis','EDA with SQL: questions and query patterns','Source: local SQLite table `launches` created from dataset_part_2.csv.')
box(55,320,400,110,'Coverage','Launch counts by site; landing rates by site and orbit; payload ranking; yearly launch and recovery trend.')
box(480,320,425,110,'Query design','GROUP BY for site/orbit/year; COUNT and SUM for denominators and successful recoveries; AVG(Class) for landing rate; ORDER BY for rankings.')
c.setFillColor(NAVY); c.roundRect(55,105,850,180,8,fill=1,stroke=0)
sql='''SELECT LaunchSite, COUNT(*) AS launches, SUM(Class) AS landed,\n       ROUND(AVG(Class)*100,1) AS landing_pct\nFROM launches GROUP BY LaunchSite ORDER BY landing_pct DESC;\n\nSELECT Orbit, COUNT(*) AS launches, ROUND(AVG(Class)*100,1) AS landing_pct\nFROM launches GROUP BY Orbit HAVING COUNT(*) >= 3 ORDER BY landing_pct DESC;'''
c.setFillColor(HexColor('#D8E9F2')); c.setFont('Courier',11)
for i,line in enumerate(sql.splitlines()): c.drawString(74,254-i*22,line)
end()

# 13 SQL by site
bg('SQL results','Site-level SQL results','Source: SQLite GROUP BY LaunchSite; 90 Falcon 9 launch records.')
table([['Launch site','Launches','Landed','Landing rate'],['KSC LC 39A','22','17','77.3%'],['VAFB SLC 4E','13','10','76.9%'],['CCAFS SLC 40','55','33','60.0%'],['All sites','90','60','66.7%']],95,385,[280,150,150,180],42,fs=12)
box(95,105,770,104,'Interpretation','CCAFS SLC 40 accounts for 61% of the sample (55/90). Its lower raw landing rate has a large effect on the overall average. Site comparisons should be read with the mission and payload mix in mind.')
end()

# 14 SQL outcomes
bg('SQL results','Orbit, payload and yearly comparisons','Source: SQLite queries against the course dataset; displayed orbit groups have n >= 3.')
table([['Orbit','Launches','Landing rate'],['SSO','5','100.0%'],['VLEO','14','85.7%'],['LEO','7','71.4%'],['PO','9','66.7%'],['ISS','21','61.9%'],['GTO','27','51.9%']],55,405,[180,115,145],30,fs=9)
table([['Payload rank','Flight','Date','Orbit','Mass kg','Landed'],['1','69','2019-11-11','VLEO','15,600','Yes'],['2','74','2020-01-29','VLEO','15,600','Yes'],['3','77','2020-03-18','VLEO','15,600','No'],['4','72','2020-01-07','VLEO','15,400','Yes'],['5','75','2020-02-17','VLEO','15,400','No']],535,405,[85,55,100,70,75,65],30,fs=8.5)
para('Orbit rates vary, but SSO has only five records. Payload ranking shows that the largest payloads include both successful and unsuccessful recoveries.',55,145,850)
end()

# 15 map method/results
bg('Interactive visual analytics','Folium: launch records and outcomes','Source: IBM course file spacex_launch_geo.csv (56 records); interactive output: assets/launch_site_map.html')
image('launch_record_markers.png',55,130,590,300)
box(670,325,235,105,'Launch pads','Star markers identify the four pads. Counts beside each pad show successful landings over all launch records at that location.')
box(670,190,235,105,'Outcome markers','Green = successful first-stage landing. Red = unsuccessful landing. The interactive Folium map clusters coincident records and opens flight, date, orbit and payload details.')
para('For this static view, coincident records are shifted by up to about 2 km so all outcomes remain visible. The interactive map uses the exact pad coordinates.',55,105,850,'small')
end()

# 16 map detail
bg('Interactive visual analytics','Folium proximity analysis','Selected map points and Haversine method: IBM Folium lab; approximate straight-line km.')
image('launch_proximity_distances.png',70,285,820,160)
table([['Launch site','Coastline','Railway','Highway','Selected city'],['CCAFS LC-40','0.93 km','1.34 km','0.65 km','51.37 km'],['CCAFS SLC-40','0.86 km','1.30 km','0.58 km','51.47 km'],['KSC LC-39A','6.61 km','0.69 km','0.84 km','52.12 km'],['VAFB SLC-4E','1.35 km','1.26 km','8.85 km','12.62 km']],75,265,[220,145,145,145,170],25,fs=8.5)
box(75,48,810,65,'Reading the pattern','Florida pads sit close to the selected rail and highway points. VAFB is farther from its selected highway point and closer to its selected city point. These are course-lab map picks, not current GIS nearest-feature measurements.')
end()

# 17 Dash method
bg('Interactive visual analytics','Plotly Dash dashboard design','Source: spacex_capstone/dash_app.py; Plotly Dash callback filters the course dataset.')
box(55,305,260,130,'Control','Launch-site dropdown filters all records to one site or all three sites.')
box(350,305,260,130,'View 1 | Outcome mix','Pie / donut summarizes successful versus unsuccessful first-stage landing labels for the selected site.')
box(645,305,260,130,'View 2 | Payload scatter','Payload mass versus flight number; color encodes landing outcome; hover reveals site and orbit.')
flow([('Dropdown value','All sites or one pad'),('Callback filter','Subset 90 rows'),('Refresh charts','Outcome mix + payload scatter')],y=130)
end()

# 18 dashboard results
bg('Interactive visual analytics','Dash results: outcome mix and payload','Source: figures reproduced from Plotly Dash views for the course dataset.')
image('dashboard_outcomes.png',70,150,390,285)
image('payload_scatter.png',470,140,430,285)
para('The dashboard changes both charts when the site selector changes. The all-site pie shows the 60/30 label split; the scatter shows that payload mass overlaps across the two outcomes.',70,110,820,'small')
end()

# 19 predictive analysis
bg('Predictive analysis','Model comparison and confusion matrix','Source: stratified 80/20 split (random_state=2); five-fold GridSearchCV on training set; seed fixed for reproducibility.')
table([['Model','Best CV accuracy','Test accuracy','Precision','Recall','F1'],['Logistic regression','86.4%','77.8%','78.6%','91.7%','84.6%'],['SVM','82.3%','77.8%','78.6%','91.7%','84.6%'],['Decision tree','89.1%','77.8%','90.0%','75.0%','81.8%'],['KNN','80.6%','66.7%','66.7%','100.0%','80.0%']],55,414,[210,140,125,115,105,90],34,fs=9)
image('confusion_matrix.png',65,65,330,165)
box(430,134,475,100,'Selected model: logistic regression','Tied for top test accuracy and has the highest F1 among the 77.8% models. Confusion matrix: TN=3, FP=3, FN=1, TP=11. It detects 11 of 12 successful recoveries but flags 3 failures as successes.')
box(430,48,475,76,'Limitations','Only 18 test launches; one prediction changes accuracy by 5.6 points. This is a historical teaching sample, not a production reliability estimate.')
end()

# 20 conclusion
bg('Conclusion','What the capstone shows','Source: course analysis results and project assets in spacex_capstone/.')
box(55,310,400,120,'Findings','Launch cadence and recovery improved over the historical window. Outcomes vary by site and orbit, while payload mass alone does not clearly separate landing success.')
box(480,310,425,120,'Predictive result','Logistic regression and SVM each score 77.8% on the held-out sample. The logistic model has the strongest F1 among the tied leaders, but test uncertainty is high.')
para('<b>Next steps:</b> expand the launch sample; use time-based validation; separate launch mission success from booster recovery; improve landing labels and unknown-pad handling; and publish the notebooks, scripts, SQL database and dashboard together.',55,245,850)
c.setFillColor(HexColor('#FFF1E3')); c.roundRect(55,96,850,86,10,fill=1,stroke=0)
para('<b>Source repository:</b> <link href="https://github.com/soumikbelel3-commits/spacex-falcon-9-capstone" color="#1B9AAA">github.com/soumikbelel3-commits/spacex-falcon-9-capstone</link>. It contains the scripts, data snapshot, analysis outputs, dashboard, interactive map and this PDF.',73,160,814,'small')
end()

c.save()
print(OUT)
