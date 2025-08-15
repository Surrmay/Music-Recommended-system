"""
recommendation_engine.py - AI-powered music recommendation system
"""

import sqlite3
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class MusicRecommendationEngine:
    def __init__(self, db_path='database/music_store.db'):
        self.db_path = db_path
        self.similarity_matrix = None
        self.track_features = None
        
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def load_track_data(self):
        """Load track data with features for recommendations"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            t.track_id,
            t.title as track_title,
            al.title as album_title,
            ar.name as artist_name,
            al.genre,
            t.duration_seconds,
            al.release_year,
            COUNT(p.purchase_id) as popularity_score,
            AVG(r.rating) as avg_rating,
            SUM(p.price) as total_revenue
        FROM tracks t
        JOIN albums al ON t.album_id = al.album_id
        JOIN artists ar ON al.artist_id = ar.artist_id
        LEFT JOIN purchases p ON t.track_id = p.track_id
        LEFT JOIN reviews r ON al.album_id = r.album_id
        GROUP BY t.track_id, t.title, al.title, ar.name, al.genre, t.duration_seconds, al.release_year
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Handle missing values
        df['popularity_score'] = df['popularity_score'].fillna(0)
        df['avg_rating'] = df['avg_rating'].fillna(3.0)
        df['total_revenue'] = df['total_revenue'].fillna(0)
        
        return df
    
    def create_content_based_features(self, df):
        """Create features for content-based recommendations"""
        # Text features (genre + artist combination)
        df['content_features'] = df['genre'] + ' ' + df['artist_name']
        
        # Vectorize text features
        tfidf = TfidfVectorizer(stop_words='english', max_features=100)
        content_matrix = tfidf.fit_transform(df['content_features'])
        
        # Numerical features
        numerical_features = ['duration_seconds', 'release_year', 'popularity_score', 'avg_rating']
        scaler = StandardScaler()
        numerical_matrix = scaler.fit_transform(df[numerical_features])
        
        # Combine features
        combined_features = np.hstack([content_matrix.toarray(), numerical_matrix])
        
        return combined_features
    
    def build_similarity_matrix(self):
        """Build similarity matrix for recommendations"""
        df = self.load_track_data()
        self.track_features = df
        
        # Create feature matrix
        features = self.create_content_based_features(df)
        
        # Calculate cosine similarity
        self.similarity_matrix = cosine_similarity(features)
        
        print("✅ Recommendation engine initialized successfully!")
        print(f"📊 Loaded {len(df)} tracks for recommendations")
        
        return self.similarity_matrix
    
    def get_content_based_recommendations(self, track_id, num_recommendations=5):
        """Get content-based recommendations for a specific track"""
        if self.similarity_matrix is None:
            self.build_similarity_matrix()
        
        try:
            # Find track index
            track_idx = self.track_features[self.track_features['track_id'] == track_id].index[0]
            
            # Get similarity scores
            sim_scores = list(enumerate(self.similarity_matrix[track_idx]))
            
            # Sort by similarity (exclude the track itself)
            sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:num_recommendations+1]
            
            # Get track indices
            track_indices = [i[0] for i in sim_scores]
            
            # Return recommended tracks
            recommendations = self.track_features.iloc[track_indices][['track_id', 'track_title', 'artist_name', 'genre', 'avg_rating']]
            recommendations['similarity_score'] = [score[1] for score in sim_scores]
            
            return recommendations
            
        except IndexError:
            return pd.DataFrame()  # Return empty if track not found
    
    def get_collaborative_recommendations(self, customer_id, num_recommendations=5):
        """Get collaborative filtering recommendations based on similar customers"""
        conn = self.get_connection()
        
        # Get customer's purchase history
        customer_query = """
        SELECT DISTINCT p.track_id 
        FROM purchases p 
        WHERE p.customer_id = ?
        """
        customer_tracks = pd.read_sql_query(customer_query, conn, params=(customer_id,))
        
        if customer_tracks.empty:
            conn.close()
            return self.get_popular_recommendations(num_recommendations)
        
        # Find similar customers (customers who bought similar tracks)
        similar_customers_query = """
        SELECT p2.customer_id, COUNT(*) as common_tracks
        FROM purchases p1
        JOIN purchases p2 ON p1.track_id = p2.track_id
        WHERE p1.customer_id = ? AND p2.customer_id != ?
        GROUP BY p2.customer_id
        ORDER BY common_tracks DESC
        LIMIT 10
        """
        similar_customers = pd.read_sql_query(similar_customers_query, conn, params=(customer_id, customer_id))
        
        if similar_customers.empty:
            conn.close()
            return self.get_popular_recommendations(num_recommendations)
        
        # Get tracks purchased by similar customers (but not by target customer)
        similar_customer_ids = tuple(similar_customers['customer_id'].tolist())
        customer_track_ids = tuple(customer_tracks['track_id'].tolist())
        
        recommendations_query = f"""
        SELECT 
            t.track_id,
            t.title as track_title,
            ar.name as artist_name,
            al.genre,
            COUNT(p.purchase_id) as recommendation_score,
            AVG(r.rating) as avg_rating
        FROM purchases p
        JOIN tracks t ON p.track_id = t.track_id
        JOIN albums al ON t.album_id = al.album_id
        JOIN artists ar ON al.artist_id = ar.artist_id
        LEFT JOIN reviews r ON al.album_id = r.album_id
        WHERE p.customer_id IN {similar_customer_ids} 
        AND p.track_id NOT IN {customer_track_ids}
        GROUP BY t.track_id, t.title, ar.name, al.genre
        ORDER BY recommendation_score DESC, avg_rating DESC
        LIMIT ?
        """
        
        recommendations = pd.read_sql_query(recommendations_query, conn, params=(num_recommendations,))
        conn.close()
        
        return recommendations
    
    def get_popular_recommendations(self, num_recommendations=5):
        """Get popular track recommendations as fallback"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            t.track_id,
            t.title as track_title,
            ar.name as artist_name,
            al.genre,
            COUNT(p.purchase_id) as popularity_score,
            AVG(r.rating) as avg_rating
        FROM tracks t
        JOIN albums al ON t.album_id = al.album_id
        JOIN artists ar ON al.artist_id = ar.artist_id
        LEFT JOIN purchases p ON t.track_id = p.track_id
        LEFT JOIN reviews r ON al.album_id = r.album_id
        GROUP BY t.track_id, t.title, ar.name, al.genre
        ORDER BY popularity_score DESC, avg_rating DESC
        LIMIT ?
        """
        
        recommendations = pd.read_sql_query(query, conn, params=(num_recommendations,))
        conn.close()
        
        return recommendations
    
    def get_genre_based_recommendations(self, preferred_genre, num_recommendations=5):
        """Get recommendations based on genre preference"""
        conn = self.get_connection()
        
        query = """
        SELECT 
            t.track_id,
            t.title as track_title,
            ar.name as artist_name,
            al.genre,
            COUNT(p.purchase_id) as popularity_score,
            AVG(r.rating) as avg_rating
        FROM tracks t
        JOIN albums al ON t.album_id = al.album_id
        JOIN artists ar ON al.artist_id = ar.artist_id
        LEFT JOIN purchases p ON t.track_id = p.track_id
        LEFT JOIN reviews r ON al.album_id = r.album_id
        WHERE LOWER(al.genre) LIKE LOWER(?)
        GROUP BY t.track_id, t.title, ar.name, al.genre
        ORDER BY popularity_score DESC, avg_rating DESC
        LIMIT ?
        """
        
        recommendations = pd.read_sql_query(query, conn, params=(f'%{preferred_genre}%', num_recommendations))
        conn.close()
        
        return recommendations
    
    def generate_mixed_recommendations(self, customer_id=None, track_id=None, genre=None, num_recommendations=10):
        """Generate mixed recommendations using multiple approaches"""
        all_recommendations = []
        
        # Content-based recommendations
        if track_id:
            content_recs = self.get_content_based_recommendations(track_id, num_recommendations//3)
            if not content_recs.empty:
                content_recs['recommendation_type'] = 'Content-Based'
                all_recommendations.append(content_recs)
        
        # Collaborative recommendations
        if customer_id:
            collab_recs = self.get_collaborative_recommendations(customer_id, num_recommendations//3)
            if not collab_recs.empty:
                collab_recs['recommendation_type'] = 'Collaborative'
                all_recommendations.append(collab_recs)
        
        # Genre-based recommendations
        if genre:
            genre_recs = self.get_genre_based_recommendations(genre, num_recommendations//3)
            if not genre_recs.empty:
                genre_recs['recommendation_type'] = 'Genre-Based'
                all_recommendations.append(genre_recs)
        
        # Popular recommendations as fallback
        if not all_recommendations:
            popular_recs = self.get_popular_recommendations(num_recommendations)
            popular_recs['recommendation_type'] = 'Popular'
            all_recommendations.append(popular_recs)
        
        # Combine all recommendations
        if all_recommendations:
            final_recommendations = pd.concat(all_recommendations, ignore_index=True)
            
            # Remove duplicates and limit results
            final_recommendations = final_recommendations.drop_duplicates(subset=['track_id']).head(num_recommendations)
            
            return final_recommendations
        
        return pd.DataFrame()

def test_recommendation_engine():
    """Test the recommendation engine"""
    engine = MusicRecommendationEngine()
    engine.build_similarity_matrix()
    
    print("\n🎵 MUSIC RECOMMENDATION ENGINE TEST")
    print("=" * 50)
    
    # Test content-based recommendations
    print("\n📀 Content-based recommendations (Track ID: 1):")
    content_recs = engine.get_content_based_recommendations(1, 5)
    for _, row in content_recs.iterrows():
        print(f"  • {row['track_title']} by {row['artist_name']} (Genre: {row['genre']}) - Score: {row['similarity_score']:.3f}")
    
    # Test collaborative recommendations
    print("\n👥 Collaborative recommendations (Customer ID: 1):")
    collab_recs = engine.get_collaborative_recommendations(1, 5)
    for _, row in collab_recs.iterrows():
        print(f"  • {row['track_title']} by {row['artist_name']} (Genre: {row['genre']})")
    
    # Test genre-based recommendations
    print("\n🎸 Genre-based recommendations (Rock):")
    genre_recs = engine.get_genre_based_recommendations("Rock", 5)
    for _, row in genre_recs.iterrows():
        print(f"  • {row['track_title']} by {row['artist_name']} (Genre: {row['genre']})")

if __name__ == "__main__":
    test_recommendation_engine()