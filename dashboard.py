"""
Bento Dashboard Generator
Creates an elegant, modern dashboard with all expense visualizations
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import plotly
from plotly.subplots import make_subplots
from pathlib import Path
import logging
import json
from config import CHARTS_DIR, OUTPUT_DIR
from datetime import datetime

logger = logging.getLogger(__name__)


class Dashboard:
    """Creates a bento-style dashboard with elegant visualizations"""
    
    def __init__(self, charts_dir: str = CHARTS_DIR):
        self.charts_dir = Path(charts_dir)
        self.charts_dir.mkdir(parents=True, exist_ok=True)
        
    def create_dashboard(self, processor):
        """Create a complete bento dashboard with all visualizations"""
        if processor.df is None or processor.df.empty:
            logger.warning("No data to create dashboard")
            return
        
        # Get data summaries
        monthly = processor.get_monthly_summary()
        yearly = processor.get_yearly_summary()
        top_merchants = processor.get_top_merchants(10)
        
        # Calculate key metrics
        total_expenses = processor.df['amount'].sum()
        avg_monthly = processor.df.groupby(processor.df['date'].dt.to_period('M'))['amount'].sum().mean()
        num_transactions = len(processor.df)
        num_months = processor.df['date'].dt.to_period('M').nunique()
        
        # Get current month spending
        current_month = processor.df['date'].dt.to_period('M').max()
        current_month_spending = processor.df[
            processor.df['date'].dt.to_period('M') == current_month
        ]['amount'].sum()
        
        # Create HTML dashboard
        html_content = self._generate_dashboard_html(
            monthly, yearly, top_merchants, processor.df,
            total_expenses, avg_monthly, num_transactions, num_months,
            current_month_spending, current_month
        )
        
        # Save dashboard
        dashboard_path = self.charts_dir / "dashboard.html"
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"Dashboard created: {dashboard_path}")
        return dashboard_path
    
    def _generate_dashboard_html(self, monthly_df, yearly_df, top_merchants_df, 
                                 transactions_df, total_expenses, avg_monthly,
                                 num_transactions, num_months, current_month_spending,
                                 current_month):
        """Generate the complete HTML dashboard"""
        
        # Create individual chart figures
        category_pie = self._create_category_pie(yearly_df)
        monthly_trends = self._create_monthly_trends(monthly_df)
        top_merchants_chart = self._create_top_merchants(top_merchants_df)
        spending_by_day = self._create_daily_spending(transactions_df)
        
        # Convert figures to JSON for embedding
        def fig_to_json(fig):
            if not fig.data:
                return "{}"
            return json.dumps(fig.to_dict(), cls=plotly.utils.PlotlyJSONEncoder)
        
        pie_json = fig_to_json(category_pie)
        trends_json = fig_to_json(monthly_trends)
        merchants_json = fig_to_json(top_merchants_chart)
        daily_json = fig_to_json(spending_by_day)
        
        # Generate complete HTML
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Expense Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-2.26.0.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%);
            padding: 8px;
            margin: 0;
            height: 100vh;
            overflow: hidden;
        }}
        
        .dashboard-container {{
            max-width: 1400px;
            margin: 0 auto;
            height: calc(100vh - 16px);
            display: flex;
            flex-direction: column;
        }}
        
        .dashboard-header {{
            text-align: center;
            color: #1a1a1a;
            margin-bottom: 10px;
            flex-shrink: 0;
        }}
        
        .dashboard-header h1 {{
            font-size: 1.6em;
            font-weight: 600;
            margin-bottom: 3px;
            color: #1a1a1a;
        }}
        
        .dashboard-header p {{
            font-size: 0.85em;
            color: #666666;
        }}
        
        .bento-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
            flex: 1;
            min-height: 0;
        }}
        
        .bento-card {{
            background: white;
            border-radius: 8px;
            padding: 18px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            border: 1px solid #e0e0e0;
            transition: box-shadow 0.2s ease;
        }}
        
        .bento-card:hover {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.12);
        }}
        
        .bento-card h2 {{
            font-size: 1.1em;
            font-weight: 600;
            color: #1a1a1a;
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 10px;
            margin-bottom: 10px;
            flex-shrink: 0;
        }}
        
        .metric-card {{
            background: white;
            border-radius: 6px;
            padding: 16px;
            box-shadow: 0 1px 4px rgba(0,0,0,0.08);
            text-align: center;
            border: 1px solid #e0e0e0;
        }}
        
        .metric-value {{
            font-size: 1.6em;
            font-weight: 600;
            color: #1a1a1a;
            margin-bottom: 6px;
        }}
        
        .metric-label {{
            font-size: 0.75em;
            color: #666666;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .chart-container {{
            width: 100%;
            height: 100%;
            min-height: 0;
        }}
        
        .full-width {{
            grid-column: 1 / -1;
        }}
        
        .bento-card {{
            display: flex;
            flex-direction: column;
            min-height: 0;
        }}
        
        .bento-card .chart-container {{
            flex: 1;
            min-height: 0;
        }}
        
        @media (max-width: 1200px) {{
            .bento-grid {{
                grid-template-columns: 1fr;
            }}
            
            .metrics-grid {{
                grid-template-columns: repeat(3, 1fr);
            }}
        }}
    </style>
</head>
<body>
    <div class="dashboard-container">
        <div class="dashboard-header">
            <h1>💰 Expense Dashboard</h1>
            <p>Your spending overview and insights</p>
        </div>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">${total_expenses:,.2f}</div>
                <div class="metric-label">Total Expenses</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">${avg_monthly:,.2f}</div>
                <div class="metric-label">Avg Monthly</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">${current_month_spending:,.2f}</div>
                <div class="metric-label">Current Month ({str(current_month)})</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{num_transactions}</div>
                <div class="metric-label">Transactions</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{num_months}</div>
                <div class="metric-label">Months Tracked</div>
            </div>
        </div>
        
        <div class="bento-grid">
            <div class="bento-card full-width">
                <h2>📊 Monthly Spending Trends</h2>
                <div class="chart-container" id="monthly-trends"></div>
            </div>
            
            <div class="bento-card">
                <h2>🥧 Category Breakdown</h2>
                <div class="chart-container" id="category-pie"></div>
            </div>
            
            <div class="bento-card">
                <h2>🏪 Top Merchants</h2>
                <div class="chart-container" id="top-merchants"></div>
            </div>
            
            <div class="bento-card">
                <h2>📅 Daily Spending Pattern</h2>
                <div class="chart-container" id="daily-spending"></div>
            </div>
        </div>
    </div>
    
    <script>
        // Render charts
        var pieData = {pie_json};
        var trendsData = {trends_json};
        var merchantsData = {merchants_json};
        var dailyData = {daily_json};
        
        if (pieData && Object.keys(pieData).length > 0) {{
            Plotly.newPlot('category-pie', pieData.data, pieData.layout, {{responsive: true}});
        }}
        if (trendsData && Object.keys(trendsData).length > 0) {{
            Plotly.newPlot('monthly-trends', trendsData.data, trendsData.layout, {{responsive: true}});
        }}
        if (merchantsData && Object.keys(merchantsData).length > 0) {{
            Plotly.newPlot('top-merchants', merchantsData.data, merchantsData.layout, {{responsive: true}});
        }}
        if (dailyData && Object.keys(dailyData).length > 0) {{
            Plotly.newPlot('daily-spending', dailyData.data, dailyData.layout, {{responsive: true}});
        }}
    </script>
        </div>
    </div>
</body>
</html>"""
        
        return html
    
    def _create_metrics_cards(self, total, avg_monthly, num_transactions, num_months, 
                             current_month_spending, current_month):
        """Create metrics visualization (not used in HTML but kept for consistency)"""
        # Metrics are displayed as HTML cards, not a chart
        return go.Figure()
    
    def _create_category_pie(self, yearly_df):
        """Create elegant pie chart for category breakdown"""
        if yearly_df.empty:
            return go.Figure()
        
        # Sort by amount
        yearly_df = yearly_df.sort_values('amount', ascending=False)
        
        # Elegant grayscale color palette
        num_categories = len(yearly_df)
        colors = [f'rgb({200 - i*15}, {200 - i*15}, {200 - i*15})' for i in range(num_categories)]
        
        fig = go.Figure(data=[go.Pie(
            labels=yearly_df['category'],
            values=yearly_df['amount'],
            hole=0.4,
            textinfo='label+percent',
            textposition='outside',
            marker=dict(
                colors=colors,
                line=dict(color='#ffffff', width=1)
            ),
            hovertemplate='<b>%{label}</b><br>$%{value:,.2f}<br>%{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.01,
                font=dict(size=10, color='#333333')
            ),
            margin=dict(l=20, r=100, t=5, b=5),
            height=280,
            font=dict(family="Arial", size=10, color='#333333'),
            paper_bgcolor='white',
            plot_bgcolor='white'
        )
        
        return fig
    
    def _create_monthly_trends(self, monthly_df):
        """Create elegant monthly trends line chart"""
        if monthly_df.empty:
            return go.Figure()
        
        monthly_df = monthly_df.copy()
        if 'year_month' in monthly_df.columns:
            monthly_df['date'] = pd.to_datetime(monthly_df['year_month'])
        else:
            return go.Figure()
        
        # Calculate total per month
        date_cols = ['year_month', 'date']
        categories = [col for col in monthly_df.columns if col not in date_cols]
        monthly_df['Total'] = monthly_df[categories].sum(axis=1)
        
        # Elegant grayscale colors
        gray_colors = ['#1a1a1a', '#4a4a4a', '#7a7a7a', '#aaaaaa', '#d0d0d0']
        
        fig = go.Figure()
        
        # Add total line
        fig.add_trace(go.Scatter(
            x=monthly_df['date'],
            y=monthly_df['Total'],
            mode='lines+markers',
            name='Total',
            line=dict(color='#1a1a1a', width=3),
            marker=dict(size=8, color='#1a1a1a'),
            hovertemplate='<b>%{x|%B %Y}</b><br>Total: $%{y:,.2f}<extra></extra>'
        ))
        
        # Add top 5 categories
        category_totals = {}
        for cat in categories:
            category_totals[cat] = monthly_df[cat].sum()
        
        top_categories = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:5]
        
        for i, (cat, total) in enumerate(top_categories):
            fig.add_trace(go.Scatter(
                x=monthly_df['date'],
                y=monthly_df[cat],
                mode='lines+markers',
                name=cat,
                line=dict(color=gray_colors[i % len(gray_colors)], width=1.5),
                marker=dict(size=5, color=gray_colors[i % len(gray_colors)]),
                hovertemplate=f'<b>{cat}</b><br>%{{x|%B %Y}}<br>$%{{y:,.2f}}<extra></extra>',
                visible='legendonly' if i > 2 else True
            ))
        
        fig.update_layout(
            xaxis=dict(
                title="Month",
                showgrid=True,
                gridcolor='#e0e0e0',
                tickformat='%b %Y',
                tickangle=-45,
                linecolor='#cccccc',
                linewidth=1
            ),
            yaxis=dict(
                title="Amount ($)",
                showgrid=True,
                gridcolor='#e0e0e0',
                tickformat='$,.0f',
                linecolor='#cccccc',
                linewidth=1
            ),
            hovermode='x unified',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.25,
                xanchor="center",
                x=0.5,
                font=dict(size=9, color='#333333')
            ),
            margin=dict(l=50, r=20, t=5, b=60),
            height=250,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial", size=10, color='#333333')
        )
        
        return fig
    
    def _create_category_trends(self, monthly_df):
        """Create stacked area chart for category trends"""
        if monthly_df.empty:
            return go.Figure()
        
        monthly_df = monthly_df.copy()
        if 'year_month' in monthly_df.columns:
            monthly_df['date'] = pd.to_datetime(monthly_df['year_month'])
        else:
            return go.Figure()
        
        date_cols = ['year_month', 'date']
        categories = [col for col in monthly_df.columns if col not in date_cols]
        
        # Get top categories by total
        category_totals = {cat: monthly_df[cat].sum() for cat in categories}
        top_categories = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)[:6]
        top_cat_names = [cat for cat, _ in top_categories]
        
        colors = px.colors.qualitative.Set3
        
        fig = go.Figure()
        
        for i, cat in enumerate(top_cat_names):
            fig.add_trace(go.Scatter(
                x=monthly_df['date'],
                y=monthly_df[cat],
                mode='lines',
                name=cat,
                stackgroup='one',
                fillcolor=colors[i % len(colors)],
                line=dict(width=0.5, color=colors[i % len(colors)]),
                hovertemplate=f'<b>{cat}</b><br>%{{x|%B %Y}}<br>$%{{y:,.2f}}<extra></extra>'
            ))
        
        fig.update_layout(
            xaxis=dict(
                title="Month",
                showgrid=True,
                gridcolor='#e2e8f0',
                tickformat='%b %Y',
                tickangle=-45
            ),
            yaxis=dict(
                title="Amount ($)",
                showgrid=True,
                gridcolor='#e2e8f0',
                tickformat='$,.0f'
            ),
            hovermode='x unified',
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.01
            ),
            margin=dict(l=60, r=120, t=20, b=80),
            height=450,
            plot_bgcolor='white',
            font=dict(family="Arial", size=11)
        )
        
        return fig
    
    def _create_top_merchants(self, top_merchants_df):
        """Create horizontal bar chart for top merchants"""
        if top_merchants_df.empty:
            return go.Figure()
        
        # Sort by amount descending (highest at top) - for horizontal bars, we want highest at top
        top_merchants_df = top_merchants_df.sort_values('total_amount', ascending=False)
        
        fig = go.Figure(data=[go.Bar(
            x=top_merchants_df['total_amount'],  # x = amount (horizontal axis)
            y=top_merchants_df['merchant'],      # y = merchant (vertical axis)
            orientation='h',  # horizontal bars
            marker=dict(
                color=top_merchants_df['total_amount'],
                colorscale='Greys',
                showscale=False,
                line=dict(color='#333333', width=0.5)
            ),
            text=[f"${x:,.2f}" for x in top_merchants_df['total_amount']],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>$%{x:,.2f}<extra></extra>'
        )])
        
        fig.update_layout(
            xaxis=dict(
                title="Total Amount ($)",
                showgrid=True,
                gridcolor='#e0e0e0',
                tickformat='$,.0f',
                side='top'
            ),
            yaxis=dict(
                title="",
                showgrid=False,
                autorange='reversed'  # Highest at top
            ),
            margin=dict(l=140, r=80, t=30, b=15),
            height=280,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial", size=11, color='#333333')
        )
        
        return fig
    
    def _create_daily_spending(self, transactions_df):
        """Create daily spending pattern chart"""
        if transactions_df.empty:
            return go.Figure()
        
        # Group by day of week
        transactions_df = transactions_df.copy()
        transactions_df['day_of_week'] = transactions_df['date'].dt.day_name()
        transactions_df['day_num'] = transactions_df['date'].dt.dayofweek
        
        daily = transactions_df.groupby(['day_of_week', 'day_num']).agg({
            'amount': ['sum', 'count']
        }).reset_index()
        daily.columns = ['day', 'day_num', 'total', 'count']
        
        # Order days properly
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily['day'] = pd.Categorical(daily['day'], categories=day_order, ordered=True)
        daily = daily.sort_values('day_num')
        
        fig = go.Figure(data=[go.Bar(
            x=daily['day'],      # x = day of week (horizontal axis)
            y=daily['total'],     # y = amount (vertical axis)
            marker=dict(
                color=daily['total'],
                colorscale='Greys',
                showscale=False,
                line=dict(color='#333333', width=0.5)
            ),
            text=[f"${x:,.2f}" for x in daily['total']],
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>Total: $%{y:,.2f}<br>Transactions: %{customdata}<extra></extra>',
            customdata=daily['count']
        )])
        
        fig.update_layout(
            xaxis=dict(
                title="Day of Week",
                showgrid=True,
                gridcolor='#e0e0e0',
                categoryorder='array',
                categoryarray=day_order
            ),
            yaxis=dict(
                title="Total Spending ($)",
                showgrid=True,
                gridcolor='#e0e0e0',
                tickformat='$,.0f'
            ),
            margin=dict(l=50, r=20, t=15, b=40),
            height=280,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial", size=11, color='#333333')
        )
        
        return fig

