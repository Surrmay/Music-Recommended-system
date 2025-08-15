# Create database schema design
schema_design = """
DATABASE SCHEMA FOR DIGITAL MUSIC STORE

Tables:
1. artists (artist_id, name, country, formed_year)
2. albums (album_id, title, artist_id, release_year, genre, price)
3. tracks (track_id, title, album_id, duration_seconds, track_number)
4. customers (customer_id, first_name, last_name, email, country, registration_date)
5. purchases (purchase_id, customer_id, track_id, purchase_date, price)
6. playlists (playlist_id, customer_id, name, created_date)
7. playlist_tracks (playlist_id, track_id, added_date)
8. reviews (review_id, customer_id, album_id, rating, review_text, review_date)

Relationships:
- artists -> albums (1:many)
- albums -> tracks (1:many)
- customers -> purchases (1:many)
- tracks -> purchases (1:many)
- customers -> playlists (1:many)
- playlists -> playlist_tracks (many:many)
- customers -> reviews (1:many)
- albums -> reviews (1:many)
"""

print(schema_design)