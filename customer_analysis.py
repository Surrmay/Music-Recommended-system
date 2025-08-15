"""
customer_analysis.py - Customer behavior analytics and insights
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

class CustomerAnalytics:
    def __init__(self, db_path='database/music_store.db'):
        self.db_path = db_path
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def top_spending_customers(self, limit=10):
        """Find customers who spend the most money"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            c.customer_id,
            c.first_name || ' ' || c.last_name as customer_name,
            c.country,
            COUNT(p.purchase_id) as total_purchases,
            SUM(p.price) as total_spent,
            AVG(p.price) as avg_purchase_amount
        FROM customers c
        JOIN purchases p ON c.customer_id = p.customer_id
        GROUP BY c.customer_id, c.first_name, c.last_name, c.country
        ORDER BY total_spent DESC
        LIMIT ?
        """
        
        df = pd.read_sql_query(query, conn, params=(limit,))
        conn.close()
        
        return df
    
    def customer_purchase_patterns(self):
        """Analyze customer purchase patterns by time"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            strftime('%Y-%m', purchase_date) as month,
            COUNT(*) as purchases,
            SUM(price) as revenue,
            COUNT(DISTINCT customer_id) as unique_customers
        FROM purchases
        GROUP BY strftime('%Y-%m', purchase_date)
        ORDER BY month
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def genre_preferences_by_country(self):
        """Analyze genre preferences by customer country"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            c.country,
            al.genre,
            COUNT(p.purchase_id) as purchases,
            SUM(p.price) as revenue
        FROM customers c
        JOIN purchases p ON c.customer_id = p.customer_id
        JOIN tracks t ON p.track_id = t.track_id
        JOIN albums al ON t.album_id = al.album_id
        GROUP BY c.country, al.genre
        ORDER BY c.country, purchases DESC
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def customer_lifetime_value(self):
        """Calculate customer lifetime value"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            c.customer_id,
            c.first_name || ' ' || c.last_name as customer_name,
            c.registration_date,
            COUNT(p.purchase_id) as total_purchases,
            SUM(p.price) as total_spent,
            AVG(p.price) as avg_order_value,
            julianday('now') - julianday(c.registration_date) as days_active,
            CASE 
                WHEN julianday('now') - julianday(c.registration_date) > 0 
                THEN SUM(p.price) / (julianday('now') - julianday(c.registration_date)) * 365
                ELSE 0 
            END as annual_value
        FROM customers c
        LEFT JOIN purchases p ON c.customer_id = p.customer_id
        GROUP BY c.customer_id, c.first_name, c.last_name, c.registration_date
        ORDER BY total_spent DESC
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def popular_tracks_analysis(self):
        """Find most popular tracks and their characteristics"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            t.track_id,
            t.title as track_title,
            al.title as album_title,
            ar.name as artist_name,
            al.genre,
            COUNT(p.purchase_id) as purchase_count,
            SUM(p.price) as total_revenue,
            AVG(r.rating) as avg_rating,
            t.duration_seconds
        FROM tracks t
        JOIN albums al ON t.album_id = al.album_id
        JOIN artists ar ON al.artist_id = ar.artist_id
        LEFT JOIN purchases p ON t.track_id = p.track_id
        LEFT JOIN reviews r ON al.album_id = r.album_id
        GROUP BY t.track_id, t.title, al.title, ar.name, al.genre, t.duration_seconds
        ORDER BY purchase_count DESC, total_revenue DESC
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df
    
    def customer_segmentation(self):
        """Segment customers based on purchase behavior"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            c.customer_id,
            c.first_name || ' ' || c.last_name as customer_name,
            COUNT(p.purchase_id) as total_purchases,
            SUM(p.price) as total_spent,
            AVG(p.price) as avg_purchase_amount,
            MAX(p.purchase_date) as last_purchase_date,
            julianday('now') - julianday(MAX(p.purchase_date)) as days_since_last_purchase
        FROM customers c
        LEFT JOIN purchases p ON c.customer_id = p.customer_id
        GROUP BY c.customer_id, c.first_name, c.last_name
        """
        
        df = pd.read_sql_query(query, conn)
        
        # Segment customers
        df['segment'] = 'New'
        df.loc[(df['total_purchases'] >= 5) & (df['total_spent'] >= 50), 'segment'] = 'Regular'
        df.loc[(df['total_purchases'] >= 10) & (df['total_spent'] >= 100), 'segment'] = 'VIP'
        df.loc[df['days_since_last_purchase'] > 90, 'segment'] = 'At Risk'
        
        conn.close()
        
        return df
    
    def generate_customer_insights(self):
        """Generate comprehensive customer insights report"""
        insights = {}
        
        # Top spenders
        insights['top_spenders'] = self.top_spending_customers()
        
        # Purchase patterns
        insights['purchase_patterns'] = self.customer_purchase_patterns()
        
        # Genre preferences
        insights['genre_preferences'] = self.genre_preferences_by_country()
        
        # Customer lifetime value
        insights['customer_ltv'] = self.customer_lifetime_value()
        
        # Popular tracks
        insights['popular_tracks'] = self.popular_tracks_analysis()
        
        # Customer segmentation
        insights['customer_segments'] = self.customer_segmentation()
        
        return insights

def display_insights(insights):
    """Display customer insights in a readable format"""
    print("=" * 60)
    print("🎵 DIGITAL MUSIC STORE - CUSTOMER ANALYTICS REPORT")
    print("=" * 60)
    
    # Top Spenders
    print("\n💰 TOP 5 SPENDING CUSTOMERS:")
    print("-" * 50)
    top_spenders = insights['top_spenders'].head()
    for _, row in top_spenders.iterrows():
        print(f"{row['customer_name']} ({row['country']}) - ${row['total_spent']:.2f} - {row['total_purchases']} purchases")
    
    # Popular Tracks
    print("\n🎵 TOP 5 MOST POPULAR TRACKS:")
    print("-" * 50)
    popular_tracks = insights['popular_tracks'].head()
    for _, row in popular_tracks.iterrows():
        print(f"'{row['track_title']}' by {row['artist_name']} - {row['purchase_count']} purchases")
    
    # Customer Segments
    print("\n👥 CUSTOMER SEGMENTATION:")
    print("-" * 50)
    segments = insights['customer_segments']['segment'].value_counts()
    for segment, count in segments.items():
        print(f"{segment}: {count} customers")
    
    # Genre Analysis
    print("\n🎸 TOP GENRES BY REVENUE:")
    print("-" * 50)
    genre_revenue = insights['genre_preferences'].groupby('genre')['revenue'].sum().sort_values(ascending=False).head()
    for genre, revenue in genre_revenue.items():
        print(f"{genre}: ${revenue:.2f}")

if __name__ == "__main__":
    analyzer = CustomerAnalytics()
    insights = analyzer.generate_customer_insights()
    display_insights(insights)