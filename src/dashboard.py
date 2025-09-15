# src/dashboard.py (new)
import io
import base64
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from datetime import datetime
import pandas as pd
from fastapi.responses import HTMLResponse
from .api import store  # Import the global DataStore instance from api.py

def generate_dashboard_html():
    try:
        current_date = datetime(2025, 9, 14)  # Set to specified date for consistent calculations

        # Compute insights dynamically
        equipment = store.equipment
        if equipment.empty:
            raise ValueError("No equipment data available")

        maintenance_df = pd.DataFrame(store.maintenance)  # Convert to DF for easier analysis
        if maintenance_df.empty:
            raise ValueError("No maintenance data available")

        # Equipment age
        equipment['installation_date'] = pd.to_datetime(equipment['installation_date'], errors='coerce')
        if equipment['installation_date'].isnull().any():
            raise ValueError("Invalid installation dates in equipment data")
        equipment['age_days'] = (current_date - equipment['installation_date']).dt.days
        avg_age = equipment['age_days'].mean() / 365.25
        oldest = equipment.loc[equipment['age_days'].idxmax()]

        # Status counts
        status_counts = equipment['status'].value_counts()

        # Type counts
        type_counts = equipment['equipment_type'].value_counts()

        # Location costs: Join and aggregate
        joined_df = pd.merge(maintenance_df, equipment[['equipment_id', 'location']], on='equipment_id', how='left')
        location_costs = joined_df.groupby('location')['cost'].sum().reset_index()
        all_locations = pd.DataFrame({'location': equipment['location'].unique()})
        location_costs = pd.merge(all_locations, location_costs, on='location', how='left').fillna(0)
        location_costs.columns = ['location', 'total_cost']

        # Maintenance types and costs
        maint_type_costs = maintenance_df.groupby('maintenance_type')['cost'].sum().reset_index()
        maint_type_costs.columns = ['maintenance_type', 'total_cost']

        # Maintenance metrics
        total_logs = len(maintenance_df)
        total_cost = maintenance_df['cost'].sum()
        avg_cost = total_cost / total_logs if total_logs > 0 else 0
        most_expensive = maintenance_df.loc[maintenance_df['cost'].idxmax()]

        # Maintenance status
        maint_status = maintenance_df['status'].value_counts()

        # Maintenance count per equipment (include all with 0)
        logs_per_eq = maintenance_df['equipment_id'].value_counts()
        all_eq = pd.DataFrame({'equipment_id': equipment['equipment_id'].unique()})
        logs_per_eq_df = pd.merge(all_eq, logs_per_eq.reset_index(name='count'), on='equipment_id', how='left').fillna(0)
        logs_per_eq_df['count'] = logs_per_eq_df['count'].astype(int)

        # Overdue maintenance
        maintenance_df['next_scheduled'] = pd.to_datetime(maintenance_df['next_scheduled'], errors='coerce')
        overdue = maintenance_df[
            (maintenance_df['status'] == 'Completed') &
            (maintenance_df['next_scheduled'] < current_date)
        ].sort_values('next_scheduled')

        # Entity relationships: Add equipment with logs summary
        eq_with_logs = pd.merge(equipment[['equipment_id', 'equipment_type', 'location']], logs_per_eq_df, on='equipment_id')
        eq_with_logs = pd.merge(eq_with_logs, location_costs.rename(columns={'location': 'location', 'total_cost': 'eq_cost'}), on='location', how='left')

        # Generate plots with Matplotlib
        def generate_pie(counts, title):
            if counts.empty:
                return ""
            fig, ax = plt.subplots(figsize=(6, 4))
            counts.plot.pie(autopct='%1.1f%%', ax=ax, colors=plt.cm.Set3.colors)
            ax.set_title(title)
            ax.set_ylabel('')
            buf = io.BytesIO()
            fig.savefig(buf, format='png', bbox_inches='tight')
            buf.seek(0)
            plt.close(fig)
            return base64.b64encode(buf.read()).decode('utf-8')

        status_pie = generate_pie(status_counts, 'Equipment Status Distribution')
        maint_status_pie = generate_pie(maint_status, 'Maintenance Status Distribution')

        def generate_bar(counts, title, xlabel, ylabel, sort=True):
            if counts.empty:
                return ""
            fig, ax = plt.subplots(figsize=(8, max(4, len(counts) * 0.5)))  # Adjust height based on number of bars
            if sort:
                counts = counts.sort_values(ascending=True)
            counts.plot.barh(ax=ax, color=plt.cm.tab10.colors)
            ax.set_title(title)
            ax.set_xlabel(ylabel)
            ax.set_ylabel(xlabel)
            ax.tick_params(axis='y', labelsize=8)
            plt.tight_layout()
            buf = io.BytesIO()
            fig.savefig(buf, format='png', bbox_inches='tight')
            buf.seek(0)
            plt.close(fig)
            return base64.b64encode(buf.read()).decode('utf-8')

        type_bar = generate_bar(type_counts, 'Equipment Type Counts', 'Type', 'Count')
        location_cost_bar = generate_bar(location_costs.set_index('location')['total_cost'], 'Location Maintenance Costs', 'Location', 'Total Cost ($)')
        maint_type_cost_bar = generate_bar(maint_type_costs.set_index('maintenance_type')['total_cost'], 'Maintenance Type Costs', 'Type', 'Total Cost ($)')
        logs_per_eq_bar = generate_bar(logs_per_eq_df.set_index('equipment_id')['count'], 'Maintenance Count per Equipment', 'Equipment ID', 'Count')

        # HTML content with horizontal layout using CSS grid/flex
        html = f"""
        <html>
        <head>
            <link href="https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;600&display=swap" rel="stylesheet">
            <title>Utility Analysis Dashboard</title>
            <style>
                body {{ font-family: 'Open Sans', sans-serif; margin: 20px; }}
                h1, h2 {{ color: #333; }}
                table {{ border-collapse: collapse; width: 100%; margin-bottom: 20px; overflow-x: auto; display: block; max-height: 300px; overflow-y: auto; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .chart-img {{ max-width: 100%; height: auto; margin: 10px 0; }}
                .container {{ display: flex; flex-wrap: wrap; justify-content: space-between; }}
                .section {{ flex: 1 1 45%; min-width: 300px; margin: 10px; padding: 15px; border: 1px solid #ddd; border-radius: 8px; background-color: #f9f9f9; overflow: auto; }}
                .full-width {{ flex: 1 1 100%; }}
                .chart-pair {{ display: flex; justify-content: space-around; }}
                .chart {{ flex: 0 1 45%; }}
                #search-results {{ margin-top: 20px; }}
                #search-results table {{ max-height: 400px; }}
            </style>
            <script>
                async function performSearch() {{
                    const searchQuery = document.getElementById('search-query').value;
                    if (!searchQuery) {{
                        document.getElementById('search-results').innerHTML = '<p>Please enter a search query.</p>';
                        return;
                    }}
                    try {{
                        const response = await fetch(`/api/search?query=${{encodeURIComponent(searchQuery)}}`);
                        if (!response.ok) {{
                            throw new Error('API error: ' + response.status);
                        }}
                        const data = await response.json();
                        let html = '<h3>Search Results for "' + searchQuery + '"</h3>';
                        html += '<h4>Equipment</h4>';
                        if (data.equipment.length > 0) {{
                            html += '<table><tr><th>ID</th><th>Type</th><th>Location</th><th>Manufacturer</th><th>Model</th><th>Status</th><th>Last Maintenance</th></tr>';
                            data.equipment.forEach(eq => {{
                                html += `<tr><td>${{eq.equipment_id}}</td><td>${{eq.equipment_type}}</td><td>${{eq.location}}</td><td>${{eq.manufacturer}}</td><td>${{eq.model}}</td><td>${{eq.status}}</td><td>${{eq.last_maintenance}}</td></tr>`;
                            }});
                            html += '</table>';
                        }} else {{
                            html += '<p>No equipment found.</p>';
                        }}
                        html += '<h4>Maintenance</h4>';
                        if (data.maintenance.length > 0) {{
                            html += '<table><tr><th>Log ID</th><th>Equipment ID</th><th>Type</th><th>Date</th><th>Technician</th><th>Description</th><th>Status</th><th>Cost</th></tr>';
                            data.maintenance.forEach(m => {{
                                html += `<tr><td>${{m.log_id}}</td><td>${{m.equipment_id}}</td><td>${{m.maintenance_type}}</td><td>${{m.date}}</td><td>${{m.technician}}</td><td>${{m.description}}</td><td>${{m.status}}</td><td>${{m.cost}}</td></tr>`;
                            }});
                            html += '</table>';
                        }} else {{
                            html += '<p>No maintenance found.</p>';
                        }}
                        document.getElementById('search-results').innerHTML = html;
                    }} catch (error) {{
                        document.getElementById('search-results').innerHTML = '<p>Error: ' + error.message + '</p>';
                    }}
                }}
            </script>
        </head>
        <body>
            <h1>Utility Data Analysis and Insights</h1>
            <p>Current Date: {current_date.strftime('%Y-%m-%d')}</p>

            <div class="container full-width">
                <div class="section full-width">
                    <h2>Search Across Entities</h2>
                    <input type="text" id="search-query" placeholder="Enter search query (e.g., transformer)">
                    <button onclick="performSearch()">Search</button>
                    <div id="search-results"></div>
                </div>
            </div>

            <div class="container">
                <div class="section">
                    <h2>1. Equipment Overview</h2>
                    <p><strong>Total Equipment:</strong> {len(equipment)}</p>
                    <p><strong>Average Equipment Age:</strong> {avg_age:.1f} years</p>
                    <p><strong>Oldest Equipment:</strong> {oldest['equipment_id']} ({oldest['equipment_type']}) at {oldest['location']}, installed on {oldest['installation_date'].strftime('%Y-%m-%d')} (~{oldest['age_days']/365.25:.1f} years old), status: {oldest['status']}</p>
                    <a href="/api/equipment/csv">Download Equipment CSV</a>
                </div>

                <div class="section">
                    <h3>Equipment Status Distribution</h3>
                    {'' if not status_pie else f'<img class="chart-img" src="data:image/png;base64,{status_pie}" alt="Equipment Status Pie Chart">'}
                    {status_counts.to_frame('Count').to_html()}
                </div>
            </div>

            <div class="container">
                <div class="section">
                    <h3>Equipment Type Counts</h3>
                    {'' if not type_bar else f'<img class="chart-img" src="data:image/png;base64,{type_bar}" alt="Equipment Type Bar Chart">'}
                    {type_counts.to_frame('Count').to_html()}
                </div>

                <div class="section">
                    <h3>Location Maintenance Costs</h3>
                    {'' if not location_cost_bar else f'<img class="chart-img" src="data:image/png;base64,{location_cost_bar}" alt="Location Costs Bar Chart">'}
                    {location_costs.to_html(index=False)}
                </div>
            </div>

            <div class="container">
                <div class="section">
                    <h2>2. Maintenance Overview</h2>
                    <p><strong>Total Maintenance Logs:</strong> {total_logs}</p>
                    <p><strong>Total Cost:</strong> ${total_cost:,.2f}</p>
                    <p><strong>Average Cost per Log:</strong> ${avg_cost:,.2f}</p>
                    <p><strong>Most Expensive Maintenance:</strong> {most_expensive['log_id']} on {most_expensive['equipment_id']} ({most_expensive['maintenance_type']}) costing ${most_expensive['cost']:,.2f} ({most_expensive['status']}, date: {most_expensive['date']}, description: "{most_expensive['description']}")</p>
                    <a href="/api/maintenance/csv">Download Maintenance CSV</a>
                </div>

                <div class="section">
                    <h3>Maintenance Status</h3>
                    {'' if not maint_status_pie else f'<img class="chart-img" src="data:image/png;base64,{maint_status_pie}" alt="Maintenance Status Pie Chart">'}
                    {maint_status.to_frame('Count').to_html()}
                </div>
            </div>

            <div class="container">
                <div class="section">
                    <h3>Maintenance Type Costs</h3>
                    {'' if not maint_type_cost_bar else f'<img class="chart-img" src="data:image/png;base64,{maint_type_cost_bar}" alt="Maintenance Type Costs Bar Chart">'}
                    {maint_type_costs.to_html(index=False)}
                </div>

                <div class="section">
                    <h3>Maintenance Count per Equipment</h3>
                    {'' if not logs_per_eq_bar else f'<img class="chart-img" src="data:image/png;base64,{logs_per_eq_bar}" alt="Maintenance Count Bar Chart">'}
                    {logs_per_eq_df.to_html(index=False)}
                </div>
            </div>

            <div class="container full-width">
                <div class="section full-width">
                    <h2>3. Overdue Maintenance</h2>
                    <p>There are {len(overdue)} overdue items—action may be needed.</p>
                    {overdue[['log_id', 'equipment_id', 'maintenance_type', 'date', 'next_scheduled', 'cost', 'status']].to_html(index=False)}
                </div>
            </div>

            <div class="container full-width">
                <div class="section full-width">
                    <h2>Entity Relationships</h2>
                    {eq_with_logs.to_html(index=False)}
                </div>
            </div>

            <div class="container full-width">
                <div class="section full-width">
                    <h2>Key Insights and Recommendations</h2>
                    <ul>
                        <li><strong>High Activity Rate:</strong> {status_counts.get('Active', 0)/len(equipment)*100:.0f}% of equipment is active, indicating good overall operational health. However, the {status_counts.get('Maintenance', 0)} under maintenance are critical—prioritize completing their "In Progress" repairs to avoid downtime.</li>
                        <li><strong>Cost Concentration:</strong> Emergency repairs are significantly more expensive (e.g., ${most_expensive['cost']:,.2f} for {most_expensive['equipment_id']}). Focus on preventive maintenance to reduce such high-cost events.</li>
                        <li><strong>Overdue Risks:</strong> {len(overdue)} out of {maint_status.get('Completed', 0)} completed maintenances are overdue. This suggests scheduling gaps—recommend reviewing and rescheduling immediately.</li>
                        <li><strong>Aging Infrastructure:</strong> Average age is over 5 years, with the oldest being a {oldest['equipment_type']} ({oldest['equipment_id']}). Older equipment may require more frequent checks; consider replacement plans for items over 7 years.</li>
                        <li><strong>Data Gaps:</strong> Not all equipment has maintenance logs (e.g., {len(equipment) - logs_per_eq_df[logs_per_eq_df['count'] > 0].shape[0]} missing). Ensure comprehensive logging. Locations are diverse, so location-based analysis could reveal patterns if more data is added.</li>
                    </ul>
                </div>
            </div>

            <footer style="text-align: center; margin-top: 20px; color: #666;">
                Created by Akash Chandra Baidya
            </footer>
        </body>
        </html>
        """
        return HTMLResponse(content=html)

    except ValueError as ve:
        error_html = f"""
        <html>
        <body>
            <h1>Error</h1>
            <p>Data processing error: {str(ve)}</p>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html)

    except KeyError as ke:
        error_html = f"""
        <html>
        <body>
            <h1>Error</h1>
            <p>Missing data field: {str(ke)}</p>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html)

    except Exception as e:
        error_html = f"""
        <html>
        <body>
            <h1>Error</h1>
            <p>Unexpected error: {str(e)}</p>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html)