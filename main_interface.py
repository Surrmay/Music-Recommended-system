"""
main_interface.py - Interactive command-line interface for the music store system
"""

import os
import sys
from datetime import datetime

# Add the current directory to Python path to import our modules
sys.path.append('.')

try:
    from create_database import create_database
    from populate_data import populate_sample_data
    from customer_analysis import CustomerAnalytics, display_insights
    from recommendation_engine import MusicRecommendationEngine
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Please make sure all required files are in the correct directories.")
    sys.exit(1)

import sqlite3
import pandas as pd

class MusicStoreInterface:
    def __init__(self):
        self.db_path = 'database/music_store.db'
        self.customer_analytics = CustomerAnalytics(self.db_path)
        self.recommendation_engine = None
        
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def check_database_exists(self):
        """Check if database exists and has data"""
        if not os.path.exists(self.db_path):
            return False
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT COUNT(*) FROM artists")
            count = cursor.fetchone()[0]
            conn.close()
            return count > 0
        except:
            conn.close()
            return False
    
    def setup_database(self):
        """Set up database and populate with sample data"""
        print("🔧 Setting up database...")
        create_database()
        
        print("📊 Populating with sample data...")
        populate_sample_data()
        
        print("✅ Database setup complete!")
    
    def display_main_menu(self):
        """Display the main menu"""
        print("\n" + "=" * 60)
        print("🎵 DIGITAL MUSIC STORE ANALYSIS SYSTEM")
        print("=" * 60)
        print("1. 📊 Customer Analytics Dashboard")
        print("2. 🎯 Music Recommendation Engine")
        print("3. 🔍 Search & Browse Music")
        print("4. 💡 Business Insights")
        print("5. 📈 Generate Reports")
        print("6. 🛠️  Database Management")
        print("0. ❌ Exit")
        print("=" * 60)
        
    def customer_analytics_menu(self):
        """Customer analytics submenu"""
        while True:
            print("\n" + "=" * 50)
            print("📊 CUSTOMER ANALYTICS")
            print("=" * 50)
            print("1. Top Spending Customers")
            print("2. Customer Purchase Patterns")
            print("3. Genre Preferences by Country")
            print("4. Customer Lifetime Value")
            print("5. Customer Segmentation")
            print("6. Generate Full Analytics Report")
            print("0. Back to Main Menu")
            
            choice = input("\nSelect option (0-6): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self.show_top_spenders()
            elif choice == '2':
                self.show_purchase_patterns()
            elif choice == '3':
                self.show_genre_preferences()
            elif choice == '4':
                self.show_customer_ltv()
            elif choice == '5':
                self.show_customer_segmentation()
            elif choice == '6':
                self.generate_full_analytics_report()
            else:
                print("❌ Invalid option. Please try again.")
    
    def recommendation_menu(self):
        """Music recommendation submenu"""
        if self.recommendation_engine is None:
            print("🔧 Initializing recommendation engine...")
            self.recommendation_engine = MusicRecommendationEngine(self.db_path)
            self.recommendation_engine.build_similarity_matrix()
        
        while True:
            print("\n" + "=" * 50)
            print("🎯 MUSIC RECOMMENDATION ENGINE")
            print("=" * 50)
            print("1. Get recommendations based on track")
            print("2. Get recommendations for customer")
            print("3. Get recommendations by genre")
            print("4. Get popular tracks")
            print("5. Generate mixed recommendations")
            print("0. Back to Main Menu")
            
            choice = input("\nSelect option (0-5): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self.recommend_by_track()
            elif choice == '2':
                self.recommend_by_customer()
            elif choice == '3':
                self.recommend_by_genre()
            elif choice == '4':
                self.show_popular_tracks()
            elif choice == '5':
                self.generate_mixed_recommendations()
            else:
                print("❌ Invalid option. Please try again.")
    
    def search_browse_menu(self):
        """Search and browse submenu"""
        while True:
            print("\n" + "=" * 50)
            print("🔍 SEARCH & BROWSE MUSIC")
            print("=" * 50)
            print("1. Search tracks by title")
            print("2. Search by artist")
            print("3. Browse by genre")
            print("4. Browse all albums")
            print("5. View track details")
            print("0. Back to Main Menu")
            
            choice = input("\nSelect option (0-5): ").strip()
            
            if choice == '0':
                break
            elif choice == '1':
                self.search_tracks()
            elif choice == '2':
                self.search_by_artist()
            elif choice == '3':
                self.browse_by_genre()
            elif choice == '4':
                self.browse_albums()
            elif choice == '5':
                self.view_track_details()
            else:
                print("❌ Invalid option. Please try again.")
    
    def show_top_spenders(self):
        """Show top spending customers"""
        print("\n💰 TOP SPENDING CUSTOMERS:")
        print("-" * 50)
        
        top_spenders = self.customer_analytics.top_spending_customers(10)
        
        for i, (_, row) in enumerate(top_spenders.iterrows(), 1):
            print(f"{i:2}. {row['customer_name']:25} ({row['country']:15}) - ${row['total_spent']:8.2f} ({row['total_purchases']:3} purchases)")
        
        input("\nPress Enter to continue...")
    
    def show_purchase_patterns(self):
        """Show customer purchase patterns"""
        print("\n📅 CUSTOMER PURCHASE PATTERNS BY MONTH:")
        print("-" * 60)
        
        patterns = self.customer_analytics.customer_purchase_patterns()
        
        print(f"{'Month':10} {'Purchases':10} {'Revenue':10} {'Unique Customers':15}")
        print("-" * 60)
        
        for _, row in patterns.iterrows():
            print(f"{row['month']:10} {row['purchases']:10} ${row['revenue']:8.2f} {row['unique_customers']:15}")
        
        input("\nPress Enter to continue...")
    
    def generate_full_analytics_report(self):
        """Generate and display full analytics report"""
        print("\n🔄 Generating comprehensive analytics report...")
        insights = self.customer_analytics.generate_customer_insights()
        display_insights(insights)
        
        input("\nPress Enter to continue...")
    
    def recommend_by_track(self):
        """Get recommendations based on a specific track"""
        # Show some tracks first
        conn = self.get_connection()
        query = "SELECT track_id, title, artist_name FROM (SELECT t.track_id, t.title, ar.name as artist_name FROM tracks t JOIN albums al ON t.album_id = al.album_id JOIN artists ar ON al.artist_id = ar.artist_id LIMIT 10)"
        tracks = pd.read_sql_query(query, conn)
        conn.close()
        
        print("\n🎵 SAMPLE TRACKS:")
        print("-" * 50)
        for _, row in tracks.iterrows():
            print(f"ID: {row['track_id']:3} - '{row['title']}' by {row['artist_name']}")
        
        try:
            track_id = int(input("\nEnter track ID for recommendations: "))
            recommendations = self.recommendation_engine.get_content_based_recommendations(track_id, 5)
            
            if recommendations.empty:
                print("❌ No recommendations found for this track.")
                return
            
            print(f"\n🎯 RECOMMENDATIONS BASED ON TRACK ID {track_id}:")
            print("-" * 60)
            for i, (_, row) in enumerate(recommendations.iterrows(), 1):
                print(f"{i}. '{row['track_title']}' by {row['artist_name']} ({row['genre']}) - Similarity: {row['similarity_score']:.3f}")
        
        except ValueError:
            print("❌ Please enter a valid track ID.")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        input("\nPress Enter to continue...")
    
    def recommend_by_customer(self):
        """Get recommendations for a specific customer"""
        try:
            customer_id = int(input("Enter customer ID (1-100): "))
            recommendations = self.recommendation_engine.get_collaborative_recommendations(customer_id, 5)
            
            print(f"\n👥 COLLABORATIVE RECOMMENDATIONS FOR CUSTOMER {customer_id}:")
            print("-" * 60)
            for i, (_, row) in enumerate(recommendations.iterrows(), 1):
                print(f"{i}. '{row['track_title']}' by {row['artist_name']} ({row['genre']})")
        
        except ValueError:
            print("❌ Please enter a valid customer ID.")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        input("\nPress Enter to continue...")
    
    def search_tracks(self):
        """Search tracks by title"""
        search_term = input("Enter track title to search: ").strip()
        
        if not search_term:
            print("❌ Please enter a search term.")
            return
        
        conn = self.get_connection()
        query = """
        SELECT t.title, ar.name as artist_name, al.title as album_title, al.genre
        FROM tracks t
        JOIN albums al ON t.album_id = al.album_id
        JOIN artists ar ON al.artist_id = ar.artist_id
        WHERE LOWER(t.title) LIKE LOWER(?)
        ORDER BY t.title
        """
        
        results = pd.read_sql_query(query, conn, params=(f'%{search_term}%',))
        conn.close()
        
        if results.empty:
            print(f"❌ No tracks found matching '{search_term}'")
        else:
            print(f"\n🔍 SEARCH RESULTS FOR '{search_term}':")
            print("-" * 80)
            for _, row in results.iterrows():
                print(f"• '{row['title']}' by {row['artist_name']} (Album: {row['album_title']}, Genre: {row['genre']})")
        
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main application loop"""
        print("🎵 Welcome to Digital Music Store Analysis System!")
        
        # Check if database exists
        if not self.check_database_exists():
            print("📋 Database not found. Setting up...")
            self.setup_database()
        else:
            print("✅ Database found and ready!")
        
        while True:
            self.display_main_menu()
            choice = input("Select option (0-6): ").strip()
            
            if choice == '0':
                print("👋 Thank you for using Digital Music Store Analysis System!")
                break
            elif choice == '1':
                self.customer_analytics_menu()
            elif choice == '2':
                self.recommendation_menu()
            elif choice == '3':
                self.search_browse_menu()
            elif choice == '4':
                print("💡 Business insights feature coming soon!")
                input("Press Enter to continue...")
            elif choice == '5':
                print("📈 Report generation feature coming soon!")
                input("Press Enter to continue...")
            elif choice == '6':
                print("🛠️  Database management feature coming soon!")
                input("Press Enter to continue...")
            else:
                print("❌ Invalid option. Please try again.")

def main():
    """Main entry point"""
    try:
        app = MusicStoreInterface()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Thanks for using the system.")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Please check your setup and try again.")

if __name__ == "__main__":
    main()