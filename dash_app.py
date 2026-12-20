"""Plotly Dash overview of landing outcomes in the IBM course dataset."""
from pathlib import Path
import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

ROOT=Path(__file__).resolve().parent
df=pd.read_csv(ROOT/'data'/'dataset_part_2.csv')
df['Landing outcome']=df['Class'].map({1:'Successful landing',0:'Unsuccessful / no landing'})
app=Dash(__name__)
app.layout=html.Div([
 html.H1('Falcon 9 First-Stage Landing Analysis'),
 html.P('Historical course sample: 90 Falcon 9 launches, 2010-2020.'),
 html.Label('Launch site'),
 dcc.Dropdown(id='site',options=[{'label':'All sites','value':'ALL'}]+[{'label':s,'value':s} for s in sorted(df.LaunchSite.unique())],value='ALL',clearable=False),
 dcc.Graph(id='outcomes'),dcc.Graph(id='payload')
],style={'maxWidth':'1100px','margin':'30px auto','fontFamily':'Arial'})

@app.callback(Output('outcomes','figure'),Output('payload','figure'),Input('site','value'))
def update(site):
 d=df if site=='ALL' else df[df.LaunchSite==site]
 counts=d['Landing outcome'].value_counts().rename_axis('Outcome').reset_index(name='Launches')
 pie=px.pie(counts,names='Outcome',values='Launches',hole=.35,title='Landing outcomes')
 scatter=px.scatter(d,x='PayloadMass',y='FlightNumber',color='Landing outcome',hover_data=['LaunchSite','Orbit'],title='Payload mass and landing outcome',labels={'PayloadMass':'Payload mass (kg)'})
 return pie,scatter

if __name__=='__main__':
 app.run(debug=False)
