import os
import re
import pickle
import webbrowser
from threading import Timer
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Global variables for caching loaded recommendation matrices in memory
movies = None
similarity = None

# A context manager that handles startup and shutdown logic
@asynccontextmanager
async def lifespan(app: FastAPI):
    global movies, similarity
    print("Loading recommendation model files (movies.pkl, similarity.pkl)...")
    try:
        movies_df = pickle.load(open("movies.pkl", "rb"))
        similarity_matrix = pickle.load(open("similarity.pkl", "rb"))
        
        # Slice movies to match similarity matrix size to prevent index out of bounds
        if movies_df is not None and similarity_matrix is not None:
            movies = movies_df.iloc[:len(similarity_matrix)].copy()
            # Add year extraction
            movies['year'] = movies['title'].str.extract(r'\((\d{4})\)')[0].fillna("N/A")
            similarity = similarity_matrix
        print(f"Loaded {len(movies)} movies successfully. System ready!")
    except Exception as e:
        print(f"Error loading models on startup: {e}")
    
    # Automatically open the web browser to the server port after 1.5 seconds
    Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:8000")).start()
    
    yield
    # Clean up matrices on shutdown to release memory
    movies = None
    similarity = None

app = FastAPI(
    title="Cinemix API",
    description="Backend for the Cinemix AI Movie Recommendation System",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper to format movie objects
def get_movie_details(idx):
    if movies is None or idx >= len(movies):
        return None
    row = movies.iloc[idx]
    return {
        "id": int(idx),
        "title": str(row["title"]),
        "genres": str(row["genres"]).split("|") if pd.notna(row["genres"]) else [],
        "year": str(row["year"])
    }

@app.get("/api/movies")
def list_movies():
    if movies is None:
        raise HTTPException(status_code=500, detail="Model data not loaded")
    
    # Return list of all movie details for search autocomplete
    result = []
    for idx, row in movies.iterrows():
        result.append({
            "id": int(idx),
            "title": str(row["title"]),
            "genres": str(row["genres"]).split("|") if pd.notna(row["genres"]) else [],
            "year": str(row["year"])
        })
    return result

@app.get("/api/recommend")
def get_recommendations(
    title: str = Query(..., description="Exact movie title to base recommendations on"),
    num: int = Query(5, ge=1, le=20, description="Number of recommendations")
):
    if movies is None or similarity is None:
        raise HTTPException(status_code=500, detail="Model data not loaded")
    
    # Find index of movie
    matching = movies[movies["title"] == title]
    if matching.empty:
        # Try case-insensitive substring search if exact matches fail
        matching = movies[movies["title"].str.contains(re.escape(title), case=False, na=False)]
        if matching.empty:
            raise HTTPException(status_code=404, detail="Movie not found")
    
    idx = matching.index[0]
    
    # Retrieve similarity distances
    try:
        distances = similarity[idx]
    except IndexError:
        raise HTTPException(status_code=400, detail="Movie index out of bounds for similarity matrix")
    
    # Sort and grab top N similar movies (excluding the query movie itself at [0])
    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:num+1]
    
    recommendations = []
    for i in movie_list:
        m_details = get_movie_details(i[0])
        if m_details:
            m_details["similarity_score"] = float(i[1])
            recommendations.append(m_details)
            
    # Include details of the query movie itself as 'query_movie'
    query_details = get_movie_details(idx)
    
    return {
        "query_movie": query_details,
        "recommendations": recommendations
    }

@app.get("/api/stats")
def get_stats():
    if movies is None:
        raise HTTPException(status_code=500, detail="Model data not loaded")
    
    # Genre counts
    flat_genres = []
    for genres_str in movies["genres"].dropna():
        flat_genres.extend(genres_str.split("|"))
    
    genre_counts = pd.Series(flat_genres).value_counts().to_dict()
    
    # Year counts
    year_counts = movies["year"].value_counts().sort_index().to_dict()
    # Filter out N/A and clean up
    if "N/A" in year_counts:
        del year_counts["N/A"]
        
    return {
        "total_movies": len(movies),
        "genre_counts": genre_counts,
        "year_counts": year_counts
    }

# Create static directory if it doesn't exist
os.makedirs("static", exist_ok=True)

# Mount static files at root /
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    print("Starting Cinemix FastAPI server on http://127.0.0.1:8000 ...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
