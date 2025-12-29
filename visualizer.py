"""
Visualization Module
Creates charts and graphs for expense analysis
"""

import pandas as pd
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
from typing import Optional
import logging
from config import CHARTS_DIR

logger = logging.getLogger(__name__)


class Visualizer:
    """Creates visualizations for expense data"""
    
    def __init__(self, charts_dir: str = CHARTS_DIR):
        self.charts_dir = Path(charts_dir)
        self.charts_dir.mkdir(parents=True, exist_ok=True)
        
        # Set matplotlib style (fallback to default if style not available)
        try:
            plt.style.use('seaborn-v0_8-darkgrid')
        except OSError:
            try:
                plt.style.use('seaborn-darkgrid')
            except OSError:
                plt.style.use('default')
        
    def create_monthly_trends(self, monthly_df: pd.DataFrame, filename: Optional[str] = None):
        """Create line chart showing monthly expense trends by category"""
        if monthly_df is None or monthly_df.empty:
            logger.warning("No data for monthly trends chart")
            return
        
        filename = filename or "monthly_trends"
        
        # Convert year_month to datetime for plotting
        monthly_df = monthly_df.copy()
        if 'year_month' in monthly_df.columns:
            monthly_df['date'] = pd.to_datetime(monthly_df['year_month'])
        else:
            logger.warning("No year_month column found")
            return
        
        # Get category columns (exclude date columns)
        date_cols = ['year_month', 'date']
        categories = [col for col in monthly_df.columns if col not in date_cols]
        
        # Create plotly figure
        fig = go.Figure()
        
        for category in categories:
            fig.add_trace(go.Scatter(
                x=monthly_df['date'],
                y=monthly_df[category],
                mode='lines+markers',
                name=category,
                line=dict(width=2)
            ))
        
        fig.update_layout(
            title='Monthly Expense Trends by Category',
            xaxis_title='Month',
            yaxis_title='Amount ($)',
            hovermode='x unified',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=500
        )
        
        # Save as HTML (interactive)
        html_path = self.charts_dir / f"{filename}.html"
        fig.write_html(str(html_path))
        logger.info(f"Created monthly trends chart: {html_path}")
        
        # Also save as PNG (static) - requires kaleido
        try:
            png_path = self.charts_dir / f"{filename}.png"
            fig.write_image(str(png_path), width=1200, height=600, scale=2)
            logger.info(f"Created monthly trends chart (PNG): {png_path}")
        except Exception as e:
            logger.warning(f"Could not save PNG image (kaleido may not be installed): {str(e)}")
        
    def create_category_breakdown(self, yearly_df: pd.DataFrame, filename: Optional[str] = None):
        """Create pie chart showing category breakdown"""
        if yearly_df is None or yearly_df.empty:
            logger.warning("No data for category breakdown chart")
            return
        
        filename = filename or "category_breakdown"
        
        # Create pie chart
        fig = go.Figure(data=[go.Pie(
            labels=yearly_df['category'],
            values=yearly_df['amount'],
            hole=0.3,
            textinfo='label+percent',
            textposition='outside'
        )])
        
        fig.update_layout(
            title='Yearly Expense Breakdown by Category',
            height=600
        )
        
        # Save as HTML
        html_path = self.charts_dir / f"{filename}.html"
        fig.write_html(str(html_path))
        logger.info(f"Created category breakdown chart: {html_path}")
        
        # Save as PNG
        try:
            png_path = self.charts_dir / f"{filename}.png"
            fig.write_image(str(png_path), width=1000, height=600, scale=2)
            logger.info(f"Created category breakdown chart (PNG): {png_path}")
        except Exception as e:
            logger.warning(f"Could not save PNG image (kaleido may not be installed): {str(e)}")
        
    def create_category_trends(self, monthly_df: pd.DataFrame, filename: Optional[str] = None):
        """Create stacked bar chart showing category trends over time"""
        if monthly_df is None or monthly_df.empty:
            logger.warning("No data for category trends chart")
            return
        
        filename = filename or "category_trends"
        
        # Convert year_month to datetime
        monthly_df = monthly_df.copy()
        if 'year_month' in monthly_df.columns:
            monthly_df['date'] = pd.to_datetime(monthly_df['year_month'])
        else:
            logger.warning("No year_month column found")
            return
        
        # Get category columns
        date_cols = ['year_month', 'date']
        categories = [col for col in monthly_df.columns if col not in date_cols]
        
        # Create stacked bar chart
        fig = go.Figure()
        
        for category in categories:
            fig.add_trace(go.Bar(
                x=monthly_df['date'],
                y=monthly_df[category],
                name=category
            ))
        
        fig.update_layout(
            title='Monthly Expenses by Category (Stacked)',
            xaxis_title='Month',
            yaxis_title='Amount ($)',
            barmode='stack',
            hovermode='x unified',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=500
        )
        
        # Save as HTML
        html_path = self.charts_dir / f"{filename}.html"
        fig.write_html(str(html_path))
        logger.info(f"Created category trends chart: {html_path}")
        
        # Save as PNG
        try:
            png_path = self.charts_dir / f"{filename}.png"
            fig.write_image(str(png_path), width=1200, height=600, scale=2)
            logger.info(f"Created category trends chart (PNG): {png_path}")
        except Exception as e:
            logger.warning(f"Could not save PNG image (kaleido may not be installed): {str(e)}")
        
    def create_top_merchants(self, top_merchants_df: pd.DataFrame, n: int = 15, filename: Optional[str] = None):
        """Create bar chart showing top merchants by spending"""
        if top_merchants_df is None or top_merchants_df.empty:
            logger.warning("No data for top merchants chart")
            return
        
        filename = filename or "top_merchants"
        
        # Take top N
        top_n = top_merchants_df.head(n).copy()
        
        # Create horizontal bar chart
        fig = go.Figure(data=[go.Bar(
            x=top_n['total_amount'],
            y=top_n['merchant'],
            orientation='h',
            text=[f"${x:,.2f}" for x in top_n['total_amount']],
            textposition='outside'
        )])
        
        fig.update_layout(
            title=f'Top {n} Merchants by Total Spending',
            xaxis_title='Total Amount ($)',
            yaxis_title='Merchant',
            yaxis={'categoryorder': 'total ascending'},
            height=max(400, n * 30)
        )
        
        # Save as HTML
        html_path = self.charts_dir / f"{filename}.html"
        fig.write_html(str(html_path))
        logger.info(f"Created top merchants chart: {html_path}")
        
        # Save as PNG
        try:
            png_path = self.charts_dir / f"{filename}.png"
            fig.write_image(str(png_path), width=1000, height=max(400, n * 30), scale=2)
            logger.info(f"Created top merchants chart (PNG): {png_path}")
        except Exception as e:
            logger.warning(f"Could not save PNG image (kaleido may not be installed): {str(e)}")
        
    def create_all_charts(self, processor):
        """Create all visualizations from an ExpenseProcessor instance"""
        if processor.df is None or processor.df.empty:
            logger.warning("No data to visualize")
            return
        
        # Monthly trends
        monthly = processor.get_monthly_summary()
        if not monthly.empty:
            self.create_monthly_trends(monthly)
            self.create_category_trends(monthly)
        
        # Category breakdown
        yearly = processor.get_yearly_summary()
        if not yearly.empty:
            self.create_category_breakdown(yearly)
        
        # Top merchants
        top_merchants = processor.get_top_merchants(15)
        if not top_merchants.empty:
            self.create_top_merchants(top_merchants)
        
        logger.info(f"All charts created in {self.charts_dir}")

