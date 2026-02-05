import numpy as np
import pandas as pd
import plotly.graph_objects as go
import dash
from dash import dcc   # updated import
from dash import html  # updated import
from dash.dependencies import Input, Output
import plotly.express as px

external_stylesheets = [
    {
        "href": "https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css",
        "rel": "stylesheet",
        "integrity": "sha384-EVSTQN3/azprG1Anm3QDgpJLIm9Nao0Yz1ztcQTwFspd3yD65VohhpuuCOmLASjC",
        "crossorigin": "anonymous"
    }
]
patients=pd.read_csv( "state_wise_daily.csv")

# Create derived columns
patients["Total"] = patients["Confirmed"] + patients["Recovered"] + patients["Deceased"]
patients["Active"] = patients["Confirmed"] - patients["Recovered"] - patients["Deceased"]

# ✅ Calculate totals using .sum()
total = patients["Total"].sum()
active = patients["Active"].sum()
recovered = patients["Recovered"].sum()
deaths = patients["Deceased"].sum()

# ✅ Place this line here, after the others
no_cases = patients["No Cases"].sum() if "No Cases" in patients.columns else 0


options = [
    {'label': 'All', 'value': 'All'},
    {'label': 'Confirmed', 'value': 'Confirmed'},
    {'label': 'Recovered', 'value': 'Recovered'},
    {'label': 'Deceased', 'value': 'Deceased'},
    {'label': 'Active', 'value': 'Active'},
]

options1 = [
    {'label': 'All', 'value': 'All'},
    {'label': 'Mask', 'value': 'Mask'},
    {'label': 'Sanitizer', 'value': 'Sanitizer'},
    {'label': 'Oxygen', 'value': 'Oxygen'},
]

options2=[
    {'label': 'All', 'value': 'status'},
    {'label': 'Red Zone', 'value': 'Red Zone'},
    {'label': 'Blue Zone', 'value': 'Blue Zone'},
    {'label': 'Green Zone', 'value': 'Green Zone'},
    {'label': 'Orange Zone', 'value': 'Orange Zone'},
]

app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
app.layout = html.Div([

    html.H1('Corona Virus Pandemic',
            style={'textAlign': 'center', "color": "white"}),

    # First row: summary cards
    html.Div([
        html.Div([
            html.Div([
                html.H3('Total Cases', className="text-light"),
                html.H4(total, className="text-light")
            ], className='card-body')
        ], className='card bg-danger col-md-3'),

        html.Div([
            html.Div([
                html.H3('Active Cases', className="text-light"),
                html.H4(active, className="text-light")
            ], className='card-body')
        ], className='card bg-info col-md-3'),

        html.Div([
            html.Div([
                html.H3('Recovered Cases', className="text-light"),
                html.H4(recovered, className="text-light")
            ], className='card-body')
        ], className='card bg-warning col-md-3'),

        html.Div([
            html.Div([
                html.H3('Total Deaths', className="text-light"),
                html.H4(deaths, className="text-light")
            ], className='card-body')
        ], className='card bg-success col-md-3'),
    ], className="row"),

    # Second row: commodities dropdown + graph
    html.Div([
        html.Div([
            html.Div([
                html.Div([
                    dcc.Dropdown(id='plot-graph', options=options1, value='All'),
                    dcc.Graph(id='graph')
                ], className='card-body')
            ], className='card bg-success'),
        ], className='col-md-6'),


        html.Div([
            html.Div([
                html.Div([
                    dcc.Dropdown(id='my_dropdown',options=options2,value='status'),
                    dcc.Graph(id='the_graph')

                ],className='card-body')
            ],className='card bg-success')
        ], className='col-md-6'),
    ], className="row"),

    # Third row: bar chart with yellow background
    html.Div([
        html.Div([
            html.Div([
                dcc.Dropdown(id='picker', options=options, value='All'),
                dcc.Graph(id='bar')
            ], className='card-body')
        ], className='card bg-warning')   # ✅ yellow card background
    ], className="row")

], className="container")


@app.callback(Output('bar', 'figure'), [Input('picker', 'value')])
def update_graph(type):
    if type == 'All':
        return {'data': [go.Bar(x=patients['State_Name'], y=patients['Total'])],
                'layout': go.Layout(title='State Total Count', plot_bgcolor='orange')}
    if type == 'Confirmed':
        return {'data': [go.Bar(x=patients['State_Name'], y=patients['Confirmed'])],
                'layout': go.Layout(title='State Confirmed Count', plot_bgcolor='orange')}
    if type == 'Recovered':
        return {'data': [go.Bar(x=patients['State_Name'], y=patients['Recovered'])],
                'layout': go.Layout(title='State Recovered Count', plot_bgcolor='orange')}
    if type == 'Deceased':
        return {'data': [go.Bar(x=patients['State_Name'], y=patients['Deceased'])],
                'layout': go.Layout(title='State Death Count', plot_bgcolor='orange')}
    if type == 'Active':
        return {'data': [go.Bar(x=patients['State_Name'], y=patients['Active'])],
                'layout': go.Layout(title='State Active Cases', plot_bgcolor='orange')}

@app.callback(Output('graph','figure'),
              [Input('plot-graph','value')])
def generate_graph(type):

    if type == 'All':
        fig = go.Figure(data=
            go.Parcoords(
                line=dict(color=patients['Confirmed'],
                          colorscale='Electric'),
                dimensions=[
                    dict(label='Confirmed', values=patients['Confirmed']),
                    dict(label='Recovered', values=patients['Recovered']),
                    dict(label='Deceased', values=patients['Deceased'])
                ]
            )
        )

        fig.update_layout(
            title='Commodities Total Count',
            plot_bgcolor='pink'
        )
        return fig

    else:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=patients['Status'],
            y=patients[type],
            mode='lines+markers',
            name=type,
            line=dict(width=3, shape='spline'),
            marker=dict(size=8),
            hovertemplate=
                "<b>Status:</b> %{x}<br>" +
                f"<b>{type}:</b> %{{y}}<br>" +
                "<extra></extra>"
        ))

        fig.update_layout(
            title=f"{type} Commodities Trend",
            xaxis_title="Status",
            yaxis_title="Count",
            hovermode="x unified",
            plot_bgcolor="pink",
            template="plotly_dark"
        )

        return fig


@app.callback(
    Output('the_graph', 'figure'),
    [Input('my_dropdown','value')]
)
def generate_graph(my_dropdown):

    if my_dropdown == 'status' or my_dropdown == 'All':
        fig = px.pie(
            data_frame=patients,
            names='Status',
            hole=0.3,
            title="Overall Zone Distribution"
        )
    else:
        fig = px.pie(
            data_frame=patients,
            values=my_dropdown,
            names='State_Name',
            hole=0.3,
            title=f"{my_dropdown} Wise Zone Distribution"
        )

    # 🔴 Add red border to pie slices
    fig.update_traces(
        marker=dict(
            line=dict(color='red', width=2)
        )
    )

    return fig


if __name__ == "__main__":
    app.run(debug=True)