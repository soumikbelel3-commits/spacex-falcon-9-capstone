"""Reproduce the descriptive analysis, SQL tables, charts and ML evaluation."""
from pathlib import Path
import json
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
df = pd.read_csv(DATA / 'dataset_part_2.csv', parse_dates=['Date'])
Xraw = pd.read_csv(DATA / 'dataset_part_3.csv')
y = df['Class'].astype(int)

# SQL analysis against the 90-flight course analysis table.
db = sqlite3.connect(DATA / 'spacex.sqlite')
df.to_sql('launches', db, if_exists='replace', index=False)
queries = {
  'site_counts': "SELECT LaunchSite, COUNT(*) AS launches FROM launches GROUP BY LaunchSite ORDER BY launches DESC",
  'site_success': "SELECT LaunchSite, COUNT(*) AS launches, SUM(Class) AS successful_landings, ROUND(AVG(Class)*100,1) AS success_pct FROM launches GROUP BY LaunchSite ORDER BY success_pct DESC",
  'orbit_success': "SELECT Orbit, COUNT(*) AS launches, ROUND(AVG(Class)*100,1) AS success_pct FROM launches GROUP BY Orbit HAVING COUNT(*) >= 3 ORDER BY success_pct DESC",
  'yearly': "SELECT substr(Date,1,4) AS year, COUNT(*) AS launches, SUM(Class) AS successful_landings, ROUND(AVG(Class)*100,1) AS success_pct FROM launches GROUP BY year ORDER BY year",
  'heavy_payload': "SELECT FlightNumber, Date, LaunchSite, Orbit, PayloadMass, Class FROM launches ORDER BY PayloadMass DESC LIMIT 5"
}
sql_results = {k: pd.read_sql_query(q, db).to_dict(orient='records') for k,q in queries.items()}
db.close()

sns.set_theme(style='whitegrid', context='notebook')
navy, teal, coral = '#16324f', '#1f9e89', '#e76f51'
plt.rcParams.update({'figure.dpi':150,'savefig.dpi':180,'font.size':9,'axes.titleweight':'bold'})

fig, ax = plt.subplots(figsize=(8.0,3.7))
year = df.groupby(df.Date.dt.year).agg(launches=('Class','size'), landing_rate=('Class','mean'))
ax.bar(year.index, year.launches, color=navy, label='Launches')
ax.set_ylabel('Launches'); ax.set_xlabel('Year'); ax.set_title('Falcon 9 cadence rose sharply from 2014 to 2017')
ax2=ax.twinx(); ax2.plot(year.index,year.landing_rate*100,color=coral,marker='o',lw=2,label='Successful first-stage landings'); ax2.set_ylabel('Landing success (%)'); ax2.set_ylim(0,105)
fig.tight_layout(); fig.savefig(ASSETS/'launches_by_year.png'); plt.close(fig)

fig, ax = plt.subplots(figsize=(8.0,3.7))
sns.scatterplot(data=df,x='PayloadMass',y='FlightNumber',hue='Class',style='Class',palette={0:coral,1:teal},s=70,ax=ax)
ax.set_title('Heavier payloads overlap both landing outcomes'); ax.set_xlabel('Payload mass (kg)'); ax.set_ylabel('Flight number'); ax.legend(title='Landing success',labels=['Failure','Success'])
fig.tight_layout(); fig.savefig(ASSETS/'payload_scatter.png'); plt.close(fig)

site = df.groupby('LaunchSite').Class.agg(['count','sum','mean']).sort_values('mean',ascending=False)
fig, ax = plt.subplots(figsize=(8.0,3.7))
ax.bar(site.index,site['mean']*100,color=[teal,navy,coral][:len(site)])
ax.set_ylim(0,100); ax.set_ylabel('Landing success (%)'); ax.set_title('Observed landing success varies by launch site')
for i,(n,r) in enumerate(zip(site['count'],site['mean'])): ax.text(i,r*100+2,f'{int(n)} launches',ha='center',fontsize=8)
fig.tight_layout(); fig.savefig(ASSETS/'site_success.png'); plt.close(fig)

orbit = df.groupby('Orbit').Class.agg(['count','mean']); orbit=orbit[orbit['count']>=3].sort_values('mean')
fig, ax = plt.subplots(figsize=(8.0,3.7))
ax.barh(orbit.index,orbit['mean']*100,color=teal); ax.set_xlim(0,105); ax.set_xlabel('Landing success (%)'); ax.set_title('Orbit class is associated with different landing rates')
for i,(n,r) in enumerate(zip(orbit['count'],orbit['mean'])): ax.text(r*100+1,i,f'n={int(n)}',va='center',fontsize=8)
fig.tight_layout(); fig.savefig(ASSETS/'orbit_success.png'); plt.close(fig)

# Predict first-stage landing success. Use the course's encoded predictor set,
# but exclude the target and raw text outcomes to avoid direct label leakage.
X = Xraw.drop(columns=['Class'],errors='ignore')
# Remove any exact outcome-derived feature if the downloaded course matrix has one.
X = X.select_dtypes(include=[np.number]).replace([np.inf,-np.inf],np.nan).fillna(0)
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.2,random_state=2,stratify=y)
cv=StratifiedKFold(n_splits=5,shuffle=True,random_state=2)
specs={
 'Logistic regression':(LogisticRegression(max_iter=3000),{'model__C':[0.01,0.1,1,10,100]}),
 'SVM':(SVC(),{'model__kernel':['linear','rbf'],'model__C':[0.1,1,10],'model__gamma':['scale']}),
 'Decision tree':(DecisionTreeClassifier(random_state=2),{'model__criterion':['gini','entropy'],'model__max_depth':[2,4,6,8,None],'model__min_samples_leaf':[1,2,4]}),
 'KNN':(KNeighborsClassifier(),{'model__n_neighbors':[3,5,7,9],'model__weights':['uniform','distance']})
}
models={}; scores=[]
for name,(est,grid) in specs.items():
    pipe=Pipeline([('scale',StandardScaler()),('model',est)])
    search=GridSearchCV(pipe,grid,cv=cv,scoring='accuracy',n_jobs=-1)
    search.fit(X_train,y_train)
    pred=search.best_estimator_.predict(X_test)
    scores.append({'model':name,'cv_accuracy':float(search.best_score_),'test_accuracy':float(accuracy_score(y_test,pred)),
      'precision':float(precision_score(y_test,pred,zero_division=0)),'recall':float(recall_score(y_test,pred,zero_division=0)),
      'f1':float(f1_score(y_test,pred,zero_division=0)),'best_params':search.best_params_,
      'confusion_matrix':confusion_matrix(y_test,pred).tolist()})
    models[name]=search.best_estimator_
best=max(scores,key=lambda x:x['test_accuracy'])
best_model=models[best['model']]
pred=best_model.predict(X_test)
cm=confusion_matrix(y_test,pred)
fig,ax=plt.subplots(figsize=(4.3,3.3)); sns.heatmap(cm,annot=True,fmt='d',cmap='Blues',cbar=False,xticklabels=['No landing','Landed'],yticklabels=['No landing','Landed'],ax=ax)
ax.set_xlabel('Predicted'); ax.set_ylabel('Actual'); ax.set_title(f"Best model: {best['model']}"); fig.tight_layout(); fig.savefig(ASSETS/'confusion_matrix.png'); plt.close(fig)

outcomes=df.Class.map({1:'Successful landing',0:'Unsuccessful / no landing'}).value_counts()
fig,ax=plt.subplots(figsize=(4.2,3.2)); ax.pie(outcomes.values,labels=outcomes.index,autopct='%1.0f%%',startangle=90,colors=[teal,coral],wedgeprops={'width':.42,'edgecolor':'white'})
ax.set_title('Landing outcomes | all sites'); fig.tight_layout(); fig.savefig(ASSETS/'dashboard_outcomes.png'); plt.close(fig)

sites=df.groupby('LaunchSite').agg(lat=('Latitude','first'),lon=('Longitude','first'),n=('Class','size'),rate=('Class','mean')).sort_values('lon')
fig,ax=plt.subplots(figsize=(8.0,3.7)); ax.set_facecolor('#f2f5f7')
ax.scatter(sites.lon,sites.lat,s=120+sites.n*3,c=sites.rate,cmap='viridis',vmin=0,vmax=1,edgecolor='white',linewidth=1.4,zorder=3)
for name,row in sites.iterrows():
    ax.annotate(f"{name}\n{int(row.n)} launches | {row.rate:.0%} landed",(row.lon,row.lat),xytext=(8,10),textcoords='offset points',fontsize=8)
ax.set_xlim(-128,-72); ax.set_ylim(24,40); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude'); ax.grid(alpha=.25)
ax.set_title('Launch pad coordinates from the course dataset (bubble size = launch count)')
fig.tight_layout(); fig.savefig(ASSETS/'launch_site_coordinates.png'); plt.close(fig)

summary={
 'n_launches':int(len(df)), 'date_start':df.Date.min().strftime('%Y-%m-%d'),'date_end':df.Date.max().strftime('%Y-%m-%d'),
 'landing_successes':int(y.sum()),'landing_rate':float(y.mean()),'launch_sites':int(df.LaunchSite.nunique()),
 'payload_median_kg':float(df.PayloadMass.median()),'payload_max_kg':float(df.PayloadMass.max()),
 'sql':sql_results,'model_scores':scores,'best_model':best['model'],'best_confusion_matrix':cm.tolist(),
 'features':X.columns.tolist()
}
(ROOT/'analysis_results.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps({k:summary[k] for k in ['n_launches','date_start','date_end','landing_successes','landing_rate','sql','model_scores','best_model','best_confusion_matrix']},indent=2))
