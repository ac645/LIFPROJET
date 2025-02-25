"""Implements statistics related classes."""

import base64
import csv
import dash
from dash import dcc, html, Input, Output, State
import dataclasses
from enum import Enum, EnumType
from flask import Flask
import io
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import threading
import zipfile

from .types import Grid
from .rules import Rules


def key_name(state: Enum):
    """Generate a suitable name for CSV field."""
    return "state_" + state.name.lower()


class StatisticsManager:
    """Output useful statistics in CSV for each iteration of game."""

    def __init__(self, cycle: int, states: EnumType):
        self.cycle = cycle
        self.states = list(states)
        fields = [(key_name(state), int, dataclasses.field(default=0)) for state in self.states]
        self.stats_fabric = dataclasses.make_dataclass("Stats", fields)
        self.historical_data = pd.DataFrame(columns=['cycle', 'state', 'count'])
        self.current_stats = {}

    def compute(self, grid: Grid, rules: Rules) -> dict[str, int]:
        """Returns a dict object from a grid."""
        stats = self.stats_fabric()

        for (x, y), cell in grid.items():
            key = key_name(cell.state)
            setattr(stats, key, getattr(stats, key) + 1)

        # not yet implemented
        # setattr(stats, key_name(rules.default_state), dead_cells)
        
        self.current_stats = {
            state: getattr(stats, key_name(state))
            for state in self.states
        }
        
        new_row = pd.DataFrame([{
            'cycle': self.cycle,
            'state': state.name,
            'count': count
        } for state, count in self.current_stats.items()])
        
        self.historical_data = pd.concat([self.historical_data, new_row], ignore_index=True)
        return stats

    def write(self, filename: str, grid: Grid, rules: Rules) -> None:
        """Write statistics in CSV format in given filename computed on grid."""

        self.cycle = 0
        
        with open(filename, "w", newline="") as f:
            fieldnames = list(dataclasses.asdict(self.stats_fabric()).keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames + ["cycle"])

            writer.writeheader()
            for iteration in grid.history:
                self.cycle += 1
                stats_dct = dataclasses.asdict(self.compute(iteration, rules))
                writer.writerow(stats_dct | {"cycle": self.cycle})

    def read_csv(self, filename: str) -> None:
        """Import data from CSV file."""
        df = pd.read_csv(filename)
        df = df.melt(id_vars=['cycle'], var_name='state', value_name='count')
        df['state'] = df['state'].str.replace('state_', '')
        self.historical_data = pd.concat([self.historical_data, df], ignore_index=True)

class SaveManager:
    """Serialize and deserialize game's iterations in JSON."""

    def deserialize(self, filename: str) -> dict:
        """Deserialize JSON data."""
        with open(filename) as f:
            return json.loads(f.read())

    def serialize(self, filename: str, grid) -> None:
        """Write statistics in JSON format in given filename computed on grid."""
        dct = {
            "cycles": len(grid.history),
            "iterations": [[{"x": x, "y": y, "state": cell.state.name}
                            for (x, y), cell in grid.cells.items()]
                           for iteration in grid.history]
        }
        with open(filename, "w") as f:
            f.write(json.dumps(dct))

    def read_json(self, filename: str) -> pd.DataFrame:
        """Import data from JSON file."""
        with open(filename) as f:
            data = json.load(f)
        
        df = pd.DataFrame(columns=['cycle', 'state', 'count'])
        for cycle, iteration in enumerate(data['iterations'], 1):
            states = [cell['state'] for cell in iteration]
            state_counts = pd.Series(states).value_counts().to_dict()
            
            for state, count in state_counts.items():
                df = pd.concat([df, pd.DataFrame({
                    'cycle': [cycle],
                    'state': [state],
                    'count': [count]
                })], ignore_index=True)
        
        return df


class DashApp:
    """Dash application for visualization."""

    def __init__(self, stats_manager: StatisticsManager, save_manager: SaveManager):
        self.stats_manager = stats_manager
        self.save_manager = save_manager
        self.server = Flask(__name__)
        self.app = dash.Dash(__name__, server=self.server)
       
        # Style for upload components
        upload_style = {
            'width': '100%',
            'height': '60px',
            'lineHeight': '60px',
            'borderWidth': '1px',
            'borderStyle': 'dashed',
            'borderRadius': '5px',
            'textAlign': 'center',
            'margin': '10px'
        }
       
        self.app.layout = html.Div([
            html.H1("Cell States Dashboard"),
            dcc.Upload(
                id='upload-csv',
                children=html.Div(['Drag and drop or ', html.A('select a CSV file')]),
                style=upload_style
            ),
            dcc.Upload(
                id='upload-json',
                children=html.Div(['Drag and drop or ', html.A('select a CSV file')]),
                style=upload_style
            ),
            dcc.Graph(id='pie-chart'),
            dcc.Slider(
                id='cycle-slider',
                min=1,
                max=1,
                step=1,
                value=1,
                marks={1: '1'}
            ),
            dcc.Graph(id='line-chart'),
            dcc.Interval(id='interval', interval=1*1000, n_intervals=0),
            html.Button("Export CSV", id='btn-csv'),
            html.Button("Export ZIP", id='btn-zip', style={'marginTop': '10px'}),
            dcc.Download(id='download-csv'),
            dcc.Download(id='download-zip'),
            html.Div(id='debug-output', style={'display': 'none'})
        ])

        self.setup_callbacks()

    def setup_callbacks(self):
        @self.app.callback(
            [Output('pie-chart', 'figure'),
             Output('line-chart', 'figure'),
             Output('cycle-slider', 'max'),
             Output('cycle-slider', 'marks'),
             Output('debug-output', 'children')],
            [Input('interval', 'n_intervals'),
             Input('cycle-slider', 'value'),
             Input('upload-csv', 'contents'),
             Input('upload-json', 'contents')],
            [State('upload-csv', 'filename'),
             State('upload-json', 'filename')]
        )
        def update_graphs(n_intervals, selected_cycle, csv_contents, json_contents, csv_filename, json_filename):
            ctx = dash.callback_context

            if ctx.triggered:
                trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
                
                if trigger_id == 'upload-csv' and csv_contents:
                    content_type, content_string = csv_contents.split(',')
                    decoded = base64.b64decode(content_string)
                    self.stats_manager.read_csv(io.StringIO(decoded.decode('utf-8')))
                
                elif trigger_id == 'upload-json' and json_contents:
                    content_type, content_string = json_contents.split(',')
                    decoded = base64.b64decode(content_string)
                    df = self.save_manager.read_json(io.StringIO(decoded.decode('utf-8')))
                    self.stats_manager.historical_data = pd.concat([
                        self.stats_manager.historical_data, 
                        df
                    ], ignore_index=True)

            hist_df = self.stats_manager.historical_data
            if not hist_df.empty:
                max_cycle = int(hist_df['cycle'].max())
                marks = {str(cycle): str(cycle) for cycle in sorted(hist_df['cycle'].unique())}
                
                df_cycle = hist_df[hist_df['cycle'] == selected_cycle]
                pie_fig = px.pie(
                    df_cycle, 
                    values='count', 
                    names='state',
                    title=f"State Distribution at Cycle {selected_cycle}"
                )
                
                line_fig = px.line(
                    hist_df,
                    x='cycle',
                    y='count',
                    color='state',
                    title='State Evolution Over Time'
                )
                
                debug_output = f"Data loaded: {len(hist_df)} records"
            else:
                pie_fig = px.pie(title="No data available")
                line_fig = px.line(title="No data available")
                max_cycle = 1
                marks = {1: '1'}
                debug_output = "Waiting for data..."

            return pie_fig, line_fig, max_cycle, marks, debug_output

        @self.app.callback(
            Output('download-csv', 'data'),
            Input('btn-csv', 'n_clicks'),
            prevent_initial_call=True
        )
        def export_csv(n_clicks):
            return dcc.send_data_frame(
                self.stats_manager.historical_data.to_csv,
                "simulation_stats.csv"
            )
        
        @self.app.callback(
            Output('download-zip', 'data'),
            Input('btn-zip', 'n_clicks'),
            [State('line-chart', 'figure')],
            prevent_initial_call=True
        )
        def export_zip(n_clicks, line_fig):
            if n_clicks is None:
                raise dash.exceptions.PreventUpdate
                
            try:
                zip_buffer = io.BytesIO()
                df = self.stats_manager.historical_data
                
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                    # Export a PNG file for each cycle of the pie chart
                    for cycle in df['cycle'].unique():
                        cycle_df = df[df['cycle'] == cycle]
                        fig = px.pie(cycle_df, 
                                    values='count', 
                                    names='state',
                                    title=f"State Distribution at Cycle {cycle}")
                        img_buffer = io.BytesIO()
                        fig.write_image(img_buffer, format='png', engine='kaleido')
                        zip_file.writestr(f'cycles/cycle_{cycle}_pie.png', img_buffer.getvalue())

                    # Export line chart
                    line_buffer = io.BytesIO()
                    go.Figure(line_fig).write_image(line_buffer, format='png', engine='kaleido')
                    zip_file.writestr('line_chart.png', line_buffer.getvalue())

                    # Export data CSV
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)
                    zip_file.writestr('simulation_data.csv', csv_buffer.getvalue())

                zip_buffer.seek(0)
                return dcc.send_bytes(zip_buffer.getvalue(), "simulation_export.zip")
                
            except Exception as e:
                print(f"ZIP export error : {str(e)}")
                return dash.no_update

class DashThread(threading.Thread):
    """Thread to run Dash server."""
    
    def __init__(self, dash_app):
        super().__init__()
        self.dash_app = dash_app
        
    def run(self):
        self.dash_app.app.run_server(debug=False, use_reloader=False)