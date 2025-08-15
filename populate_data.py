"""
populate_data.py - Populates the database with sample music store data
"""

import sqlite3
import random
from datetime import datetime, timedelta

def populate_sample_data():
    """Populate database with realistic sample data"""
    
    conn = sqlite3.connect('database/music_store.db')
    cursor = conn.cursor()
    
    # Sample data
    artists_data = [
        ("The Beatles", "United Kingdom", 1960),
        ("Led Zeppelin", "United Kingdom", 1968),
        ("Queen", "United Kingdom", 1970),
        ("Pink Floyd", "United Kingdom", 1965),
        ("AC/DC", "Australia", 1973),
        ("Metallica", "United States", 1981),
        ("Nirvana", "United States", 1987),
        ("Radiohead", "United Kingdom", 1985),
        ("Red Hot Chili Peppers", "United States", 1982),
        ("Coldplay", "United Kingdom", 1996),
        ("Imagine Dragons", "United States", 2008),
        ("Ed Sheeran", "United Kingdom", 2011),
        ("Adele", "United Kingdom", 2006),
        ("Taylor Swift", "United States", 2004),
        ("Billie Eilish", "United States", 2015)
    ]
    
    albums_data = [
        ("Abbey Road", 1, 1969, "Rock", 12.99),
        ("Sgt. Pepper's Lonely Hearts Club Band", 1, 1967, "Rock", 11.99),
        ("Led Zeppelin IV", 2, 1971, "Rock", 13.99),
        ("Physical Graffiti", 2, 1975, "Rock", 14.99),
        ("A Night at the Opera", 3, 1975, "Rock", 12.99),
        ("News of the World", 3, 1977, "Rock", 11.99),
        ("The Dark Side of the Moon", 4, 1973, "Progressive Rock", 13.99),
        ("The Wall", 4, 1979, "Progressive Rock", 15.99),
        ("Back in Black", 5, 1980, "Hard Rock", 12.99),
        ("Highway to Hell", 5, 1979, "Hard Rock", 11.99),
        ("Master of Puppets", 6, 1986, "Metal", 13.99),
        ("Metallica (Black Album)", 6, 1991, "Metal", 12.99),
        ("Nevermind", 7, 1991, "Grunge", 12.99),
        ("OK Computer", 8, 1997, "Alternative Rock", 13.99),
        ("Blood Sugar Sex Magik", 9, 1991, "Alternative Rock", 12.99),
        ("Parachutes", 10, 2000, "Alternative Rock", 11.99),
        ("Night Visions", 11, 2012, "Pop Rock", 9.99),
        ("÷ (Divide)", 12, 2017, "Pop", 9.99),
        ("21", 13, 2011, "Pop", 10.99),
        ("1989", 14, 2014, "Pop", 9.99),
        ("When We All Fall Asleep, Where Do We Go?", 15, 2019, "Pop", 9.99)
    ]
    
    # Insert artists
    cursor.executemany("INSERT INTO artists (name, country, formed_year) VALUES (?, ?, ?)", artists_data)
    
    # Insert albums
    cursor.executemany("INSERT INTO albums (title, artist_id, release_year, genre, price) VALUES (?, ?, ?, ?, ?)", albums_data)
    
    # Generate tracks for each album
    tracks_data = []
    track_id = 1
    for album_id in range(1, 22):  # 21 albums
        num_tracks = random.randint(8, 15)  # Random number of tracks per album
        for track_num in range(1, num_tracks + 1):
            track_title = f"Track {track_num}"
            duration = random.randint(180, 360)  # 3-6 minutes
            price = round(random.uniform(0.99, 1.99), 2)
            tracks_data.append((track_title, album_id, duration, track_num, price))
    
    cursor.executemany("INSERT INTO tracks (title, album_id, duration_seconds, track_number, price) VALUES (?, ?, ?, ?, ?)", tracks_data)
    
    # Generate customers
    first_names = ["John", "Jane", "Michael", "Sarah", "David", "Emma", "James", "Emily", "Robert", "Lisa",
                  "William", "Jessica", "Richard", "Ashley", "Joseph", "Amanda", "Thomas", "Melissa", "Christopher", "Deborah"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                 "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]
    countries = ["United States", "Canada", "United Kingdom", "Australia", "Germany", "France", "Japan", "Brazil", "India", "Mexico"]
    
    customers_data = []
    for i in range(100):  # 100 customers
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        email = f"{first_name.lower()}.{last_name.lower()}{i}@email.com"
        country = random.choice(countries)
        customers_data.append((first_name, last_name, email, country))
    
    cursor.executemany("INSERT INTO customers (first_name, last_name, email, country) VALUES (?, ?, ?, ?)", customers_data)
    
    # Generate purchases (simulate buying patterns)
    purchases_data = []
    for _ in range(500):  # 500 purchases
        customer_id = random.randint(1, 100)
        track_id = random.randint(1, len(tracks_data))
        
        # Get track price
        cursor.execute("SELECT price FROM tracks WHERE track_id = ?", (track_id,))
        price = cursor.fetchone()[0]
        
        # Random purchase date in last year
        days_ago = random.randint(1, 365)
        purchase_date = datetime.now() - timedelta(days=days_ago)
        
        purchases_data.append((customer_id, track_id, purchase_date.strftime('%Y-%m-%d %H:%M:%S'), price))
    
    cursor.executemany("INSERT INTO purchases (customer_id, track_id, purchase_date, price) VALUES (?, ?, ?, ?)", purchases_data)
    
    # Generate some playlists
    playlist_names = ["My Favorites", "Workout Mix", "Chill Vibes", "Party Hits", "Study Music", "Road Trip", "Throwback", "Feel Good"]
    playlists_data = []
    for i in range(50):  # 50 playlists
        customer_id = random.randint(1, 100)
        name = random.choice(playlist_names) + f" #{i+1}"
        playlists_data.append((customer_id, name))
    
    cursor.executemany("INSERT INTO playlists (customer_id, name) VALUES (?, ?)", playlists_data)
    
    # Generate playlist tracks
    playlist_tracks_data = []
    for playlist_id in range(1, 51):  # 50 playlists
        num_tracks = random.randint(5, 20)
        for _ in range(num_tracks):
            track_id = random.randint(1, len(tracks_data))
            playlist_tracks_data.append((playlist_id, track_id))
    
    cursor.executemany("INSERT OR IGNORE INTO playlist_tracks (playlist_id, track_id) VALUES (?, ?)", playlist_tracks_data)
    
    # Generate reviews
    review_texts = [
        "Amazing album! Love every track.",
        "Great music, highly recommend!",
        "Not bad, but could be better.",
        "Fantastic production quality.",
        "One of my all-time favorites!",
        "Good songs but a bit repetitive.",
        "Excellent vocals and instruments.",
        "Perfect for background music.",
        "Really enjoyed this album.",
        "Not my style but well made."
    ]
    
    reviews_data = []
    for _ in range(200):  # 200 reviews
        customer_id = random.randint(1, 100)
        album_id = random.randint(1, 21)
        rating = random.randint(1, 5)
        review_text = random.choice(review_texts)
        
        days_ago = random.randint(1, 365)
        review_date = datetime.now() - timedelta(days=days_ago)
        
        reviews_data.append((customer_id, album_id, rating, review_text, review_date.strftime('%Y-%m-%d %H:%M:%S')))
    
    cursor.executemany("INSERT INTO reviews (customer_id, album_id, rating, review_text, review_date) VALUES (?, ?, ?, ?, ?)", reviews_data)
    
    conn.commit()
    conn.close()
    
    print("✅ Sample data populated successfully!")
    print(f"📊 Added: {len(artists_data)} artists, {len(albums_data)} albums, {len(tracks_data)} tracks")
    print(f"👥 Added: {len(customers_data)} customers, {len(purchases_data)} purchases")
    print(f"🎵 Added: {len(playlists_data)} playlists, {len(reviews_data)} reviews")

if __name__ == "__main__":
    populate_sample_data()