import streamlit as st
import pickle
import requests
import re
import pandas as pd
import random

# 1. PAGE SETUP
st.set_page_config(
    page_title="Cinemix - AI Movie Recommender",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. INJECT BEAUTIFUL GLASSMORPHIC DARK-THEME CSS
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    /* General Fonts */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    /* Force text to white */
html,
body,
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stSidebar"],
label,
p,
span,
div,
h1,h2,h3,h4,h5,h6{
    color:#ffffff !important;
}
{


/* Input fields */
.stTextInput input,
.stSelectbox div[data-baseweb="select"]{
    background:radial-gradient(circle at 50% 50%, #0f1026 0%, #07070b 100%);;
    color:white !important;
}

/* Dropdown menu */
div[data-baseweb="popover"] *{
    color:black !important;
}

/* Buttons */
.stButton button{
    background:#4f46e5;
    color:white;
}
    /* Title Stylings */
    .app-title-gradient {
        background: linear-gradient(90deg, #a78bfa 0%, #6366f1 50%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 3.5rem;
        margin-bottom: 0px;
        letter-spacing: -1px;
    }
    
    .app-subtitle {
        color: #94a3b8;
        font-size: 1.15rem;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Sidebar Overrides */
    section[data-testid="stSidebar"] {
        background-color: #080911 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.1);
    }

    /* Custom Movie Recommendation Grid Card styling */
    .movie-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 16px;
        padding: 0px;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        position: relative;
        height: 100%;
        display: flex;
        flex-direction: column;
        backdrop-filter: blur(10px);
        margin-bottom: 20px;
    }
    
    .movie-card:hover {
        transform: translateY(-8px);
        border-color: rgba(139, 92, 246, 0.5);
        box-shadow: 0 12px 28px rgba(139, 92, 246, 0.2);
    }
    
    .movie-card img {
        width: 100%;
        height: 270px;
        border-radius: 16px 16px 0 0;
        object-fit: cover;
        transition: transform 0.5s ease;
    }
    
    .movie-card:hover img {
        transform: scale(1.04);
    }
    
    .movie-info {
        padding: 14px;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    
    .movie-title {
        font-family: 'Outfit', sans-serif;
        color: #ffffff;
        font-size: 1.05rem;
        font-weight: 600;
        margin-bottom: 8px;
        line-height: 1.3;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        height: 2.7rem;
    }
    
    .movie-metadata {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.8rem;
        color: #94a3b8;
    }
    
    .rating-badge {
        background: rgba(234, 179, 8, 0.15);
        color: #facc15;
        padding: 2px 6px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.78rem;
        display: inline-flex;
        align-items: center;
        gap: 3px;
    }
    
    .genre-badge {
        background: rgba(99, 102, 241, 0.12);
        color: #818cf8;
        padding: 2px 6px;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 500;
        border: 1px solid rgba(99, 102, 241, 0.15);
    }
    
    /* Fallback Poster Card (when TMDB fails / offline) */
    .fallback-poster {
        width: 100%;
        height: 270px;
        background: linear-gradient(135deg, #18192d 0%, #090a12 100%);
        border-radius: 16px 16px 0 0;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding: 15px;
        box-sizing: border-box;
        text-align: center;
    }
    
    .fallback-icon {
        font-size: 2.8rem;
        margin-bottom: 10px;
    }
    
    .fallback-title {
        color: #e2e8f0;
        font-weight: 600;
        font-size: 0.95rem;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Cinematic Hero Layout */
    .hero-container {
        background: linear-gradient(180deg, rgba(17, 18, 36, 0.75) 0%, rgba(9, 10, 16, 0.95) 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        padding: 24px;
        margin-bottom: 30px;
        backdrop-filter: blur(20px);
    }
    
    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 8px;
        font-family: 'Outfit', sans-serif;
        letter-spacing: -0.5px;
    }
    
    /* Custom Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: transparent;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 25px;
    }

    .stTabs [data-baseweb="tab"] {
        height: 48px;
        background-color: rgba(255, 255, 255, 0.02);
        border-radius: 12px 12px 0px 0px;
        color: #94a3b8;
        font-weight: 500;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-bottom: none;
        transition: all 0.3s ease;
        padding: 0px 24px;
        font-size: 0.95rem;
    }

    .stTabs [aria-selected="true"] {
        background-color: rgba(99, 102, 241, 0.15) !important;
        color: #a5b4fc !important;
        border-color: rgba(99, 102, 241, 0.4) !important;
        font-weight: 700;
    }
    
    /* Metrics Boxes */
    div[data-testid="stMetricValue"] {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        color: #ffffff;
        font-size: 1.8rem;
    }
    
    div[data-testid="stMetricLabel"] {
        color: #94a3b8;
        font-size: 0.85rem;
    }
    
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 12px 16px;
    }

    /* Dev Portfolio Styling */
    .dev-card {
        background: linear-gradient(135deg, rgba(20, 21, 46, 0.7) 0%, rgba(9, 10, 16, 0.9) 100%);
        border: 1px solid rgba(99, 102, 241, 0.25);
        border-radius: 24px;
        padding: 35px;
        margin-top: 15px;
        backdrop-filter: blur(15px);
        box-shadow: 0 15px 30px rgba(0, 0, 0, 0.3);
    }
    
    .skill-tag {
        background: rgba(99, 102, 241, 0.15);
        color: #a5b4fc;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-block;
        margin: 5px 6px 5px 0px;
        border: 1px solid rgba(99, 102, 241, 0.2);
    }
    
    /* Code block styling */
    .stCodeBlock {
        background-color: #0b0c16 !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# 3. GENRE AND CONSTANTS MAPPING
TMDB_GENRES = {
    28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy", 80: "Crime",
    99: "Documentary", 18: "Drama", 10751: "Family", 14: "Fantasy", 36: "History",
    27: "Horror", 10402: "Music", 9648: "Mystery", 10749: "Romance", 878: "Sci-Fi",
    10770: "TV Movie", 53: "Thriller", 10752: "War", 37: "Western"
}

# 4. LOAD DATASETS WITH STREAMLIT CACHING
@st.cache_resource(show_spinner=True)
def load_model_data():
    try:
        movies_df = pickle.load(open("movies.pkl", "rb"))
        similarity_matrix = pickle.load(open("similarity.pkl", "rb"))
        # Slice movies_df to match similarity matrix size to prevent index out of bounds errors
        if movies_df is not None and similarity_matrix is not None:
            movies_df = movies_df.iloc[:len(similarity_matrix)]
        return movies_df, similarity_matrix
    except Exception as e:
        st.error(f"Failed to load dataset files movies.pkl and similarity.pkl. Error: {e}")
        return None, None

movies, similarity = load_model_data()

# 5. SIDEBAR SETTINGS & PROFILE CUSTOMIZATION
st.sidebar.markdown("<div style='text-align: center;'><h2 style='color: #a5b4fc; font-family: Outfit; font-weight: 800; font-size: 1.8rem; margin-bottom: 5px;'>🎥 System Controls</h2><p style='color: #94a3b8; font-size: 0.85rem; margin-top:0px;'>Customize your showcase app</p></div>", unsafe_allow_html=True)
st.sidebar.divider()

# TMDB Key Setup
st.sidebar.subheader("🔑 API Settings")
tmdb_key_input = st.sidebar.text_input(
    "TMDB API Key (Pre-configured)", 
    value="8265bd1679663a7ea12ac168da84d2e8",
    type="password",
    help="Using a default public API key. Replace with your own key if it gets rate limited."
)
st.session_state["tmdb_api_key"] = tmdb_key_input



# 6. CACHED MOVIE POSTER & METADATA FETCHING
@st.cache_data(show_spinner=False)
def fetch_movie_details(movie_title):
    api_key = st.session_state.get("tmdb_api_key", "8265bd1679663a7ea12ac168da84d2e8")
    
    # Preprocess movie title
    clean_title = movie_title
    year = None
    
    # Try extracting year from formatting like "Toy Story (1995)"
    match = re.search(r'^(.*?)\s*\((\d{4})\)\s*$', movie_title)
    if match:
        clean_title = match.group(1).strip()
        year = match.group(2)
        
        # Format text suffix (e.g. "American President, The" -> "The American President")
        suffixes = [", The", ", A", ", An"]
        for suffix in suffixes:
            if clean_title.endswith(suffix):
                clean_title = suffix.replace(", ", "") + " " + clean_title[:-len(suffix)]
                break

    url = f"https://api.themoviedb.org/3/search/movie?api_key={api_key}&query={requests.utils.quote(clean_title)}"
    if year:
        url += f"&year={year}"
        
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            if results:
                movie_data = results[0]
                poster_path = movie_data.get("poster_path")
                backdrop_path = movie_data.get("backdrop_path")
                
                poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else None
                backdrop_url = f"https://image.tmdb.org/t/p/w1280{backdrop_path}" if backdrop_path else None
                
                return {
                    "poster": poster_url,
                    "backdrop": backdrop_url,
                    "overview": movie_data.get("overview", "No synopsis available for this movie."),
                    "rating": movie_data.get("vote_average", 0.0),
                    "release_date": movie_data.get("release_date", "Unknown"),
                    "title": movie_data.get("title", clean_title),
                    "genres": movie_data.get("genre_ids", [])
                }
    except Exception:
        pass
        
    # Return placeholder data if TMDB request fails
    return {
        "poster": None,
        "backdrop": None,
        "overview": "Plot synopsis could not be loaded because the system is running offline or API request failed.",
        "rating": 0.0,
        "release_date": "N/A",
        "title": movie_title,
        "genres": []
    }

# 7. RECOMMENDATION ALGORITHM
def recommend(movie_title, num_rec=5):
    try:
        # Get index of the selected movie
        index = movies[movies["title"] == movie_title].index[0]
    except IndexError:
        return []
        
    # Retrieve similarity distances
    distances = similarity[index]
    
    # Sort and grab top N similar movies (excluding the movie itself at [0])
    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:num_rec+1]
    
    recommended_movies = []
    for i in movie_list:
        recommended_movies.append(movies.iloc[i[0]].title)
        
    return recommended_movies

# 8. MAIN USER INTERFACE LOGIC
if movies is not None and similarity is not None:
    # App Title & Header
    st.markdown("<h1 class='app-title-gradient'>🎬 Cinemix</h1>", unsafe_allow_html=True)
    st.markdown("<p class='app-subtitle'>A Premium AI-Powered Movie Recommendation System & Showcase Project</p>", unsafe_allow_html=True)
    
    # Tab Layout Navigation
    tab1, tab2, tab3 = st.tabs([
        "🍿 Movie Recommender", 
        "🔍 Discover & Explore", 
        "📊 System Insights", 
       
    ])
    
    # Initialize Movie State
    if "selected_movie" not in st.session_state:
        # Default starting movie
        st.session_state["selected_movie"] = "Toy Story (1995)"
    
    # ------------------ TAB 1: MOVIE RECOMMENDER ------------------
    with tab1:
        st.markdown("<h3 style='margin-bottom:15px; color:#ffffff;'>🤖 Match Your Taste</h3>", unsafe_allow_html=True)
        
        # Movie list for selectbox
        movie_list = list(movies["title"].values)
        
        # Calculate selected movie index
        try:
            default_idx = movie_list.index(st.session_state["selected_movie"])
        except ValueError:
            default_idx = 0
            
        col_select, col_slider = st.columns([3, 1])
        with col_select:
            selected_movie_box = st.selectbox(
                "Search and select a movie:",
                movie_list,
                index=default_idx,
                key="recommender_selectbox"
            )
            st.session_state["selected_movie"] = selected_movie_box
        with col_slider:
            num_recommendations = st.slider(
                "Recommendation count:",
                min_value=5,
                max_value=15,
                value=5,
                step=5
            )
            
        col_btn1, col_btn2, _ = st.columns([1.5, 1.5, 5])
        with col_btn1:
            get_rec_button = st.button("🍿 Recommend", use_container_width=True)
        with col_btn2:
            surprise_btn = st.button("🎲 Surprise Me!", use_container_width=True)
            if surprise_btn:
                # Select random movie
                random_movie = random.choice(movie_list)
                st.session_state["selected_movie"] = random_movie
                st.session_state["recommendation_triggered"] = True
                st.rerun()
                
        # Trigger recommendations on button click or from session trigger
        if get_rec_button or st.session_state.get("recommendation_triggered", False):
            # Reset the surprise trigger
            st.session_state["recommendation_triggered"] = False
            
            # Display Recommendations Detail Hero & Grid
            st.write("")
            st.markdown("<div class='hero-container'>", unsafe_allow_html=True)
            
            # 1. Fetch details of selected movie
            hero_details = fetch_movie_details(st.session_state["selected_movie"])
            
            # 2. Render Hero Container
            col_hero_1, col_hero_2 = st.columns([1, 2.5])
            with col_hero_1:
                if hero_details["poster"]:
                    st.image(hero_details["poster"], use_container_width=True)
                else:
                    st.markdown(f'<div class="fallback-poster" style="height:360px;"><div class="fallback-icon">🎬</div><div class="fallback-title">{hero_details["title"]}</div></div>', unsafe_allow_html=True)
            with col_hero_2:
                st.markdown(f'<div class="hero-title">{hero_details["title"]}</div>', unsafe_allow_html=True)
                
                # Release year and rating
                year_match = re.search(r'\((\d{4})\)', st.session_state["selected_movie"])
                year = year_match.group(1) if year_match else "Unknown"
                st.write(f"**Year:** {year} | **Rating:** ⭐ {hero_details['rating']:.1f} / 10")
                
                # Genres
                local_genres_row = movies[movies["title"] == st.session_state["selected_movie"]]
                if not local_genres_row.empty:
                    genres = local_genres_row.iloc[0]["genres"].split("|")
                    st.write("**Genres:** " + ", ".join(genres))
                    
                st.write(f"**Synopsis:**\n{hero_details['overview']}")
                
            st.markdown("</div>", unsafe_allow_html=True)
            st.divider()
            
            # 3. Get recommendations
            with st.spinner("🤖 Calculating similarities & querying TMDB..."):
                result_movies = recommend(st.session_state["selected_movie"], num_recommendations)
                
            if result_movies:
                st.markdown("<h3 style='margin-bottom:20px; color:#ffffff;'>🍿 Because you liked this, you might love:</h3>", unsafe_allow_html=True)
                
                # Display in a grid of 5 columns
                num_cols = 5
                
                # Generate rows
                for r_idx in range((num_recommendations + num_cols - 1) // num_cols):
                    cols = st.columns(num_cols)
                    start_i = r_idx * num_cols
                    for c_idx in range(num_cols):
                        curr_i = start_i + c_idx
                        if curr_i < len(result_movies):
                            rec_movie = result_movies[curr_i]
                            with cols[c_idx]:
                                # Fetch details
                                details = fetch_movie_details(rec_movie)
                                rec_year_match = re.search(r'\((\d{4})\)', rec_movie)
                                rec_year = rec_year_match.group(1) if rec_year_match else "N/A"
                                
                                # Genres list
                                genres_list = details["genres"]
                                genre_names = [TMDB_GENRES[gid] for gid in genres_list[:2] if gid in TMDB_GENRES]
                                if not genre_names:
                                    rec_local_genres = movies[movies["title"] == rec_movie]
                                    if not rec_local_genres.empty:
                                        genre_names = rec_local_genres.iloc[0]["genres"].split("|")[:2]
                                        
                                genres_html = "".join([f'<span class="genre-badge" style="margin-right:3px;">{g}</span>' for g in genre_names])
                                
                                poster_url = details["poster"]
                                movie_title_clean = details["title"]
                                rating = details["rating"]
                                
                                if poster_url:
                                    card_html = f"""
                                    <div class="movie-card">
                                        <img src="{poster_url}" alt="{movie_title_clean}">
                                        <div class="movie-info">
                                            <div class="movie-title">{movie_title_clean}</div>
                                            <div class="movie-metadata">
                                                <span class="rating-badge">⭐ {rating:.1f}</span>
                                                <span>📅 {rec_year}</span>
                                            </div>
                                            <div style="margin-top: 8px; display: flex; gap: 4px; flex-wrap: wrap;">
                                                {genres_html}
                                            </div>
                                        </div>
                                    </div>
                                    """
                                else:
                                    card_html = f"""
                                    <div class="movie-card">
                                        <div class="fallback-poster" style="height:270px;">
                                            <div class="fallback-icon" style="font-size:2rem;">🎬</div>
                                            <div class="fallback-title" style="font-size:0.9rem;">{movie_title_clean}</div>
                                        </div>
                                        <div class="movie-info">
                                            <div class="movie-title">{movie_title_clean}</div>
                                            <div class="movie-metadata">
                                                <span class="rating-badge">⭐ {rating:.1f}</span>
                                                <span>📅 {rec_year}</span>
                                            </div>
                                            <div style="margin-top: 8px; display: flex; gap: 4px; flex-wrap: wrap;">
                                                {genres_html}
                                            </div>
                                        </div>
                                    </div>
                                    """
                                st.markdown(card_html, unsafe_allow_html=True)
                                
                # Expander for plot descriptions
                st.write("")
                with st.expander("📖 Expand to view Plot Synopses of Recommended Movies"):
                    for rec_movie in result_movies:
                        details = fetch_movie_details(rec_movie)
                        col_rec_1, col_rec_2 = st.columns([1, 6])
                        with col_rec_1:
                            if details["poster"]:
                                st.image(details["poster"], use_container_width=True)
                            else:
                                st.markdown(f'<div class="fallback-poster" style="height:120px; padding: 5px;"><div class="fallback-icon" style="font-size:1.5rem; margin-bottom: 5px;">🎬</div></div>', unsafe_allow_html=True)
                        with col_rec_2:
                            st.subheader(details["title"])
                            st.write(f"**Rating:** ⭐ {details['rating']:.1f} | **Release Date:** {details['release_date']}")
                            st.write(f"**Synopsis:** {details['overview']}")
                            st.divider()
            else:
                st.error("Could not load recommendations. Please check if the source file is correct.")
        else:
            st.info("👈 Select a movie from the search box above and click 'Recommend' or click 'Surprise Me!' to begin exploring recommendations.")
            
    # ------------------ TAB 2: DISCOVER & EXPLORE ------------------
    with tab2:
        st.markdown("<h3 style='margin-bottom:15px; color:#ffffff;'>🔍 Discover Movies By Genre</h3>", unsafe_allow_html=True)
        
        # Extract unique genres list from data
        all_genres = sorted(list(set([genre for sublist in movies['genres'].str.split('|').dropna() for genre in sublist])))
        
        selected_genre = st.selectbox(
            "Select Genre:",
            ["All"] + all_genres
        )
        
        search_keyword = st.text_input("Search movie title by keyword:")
        
        # Filter movies
        filtered_df = movies.copy()
        if selected_genre != "All":
            filtered_df = filtered_df[filtered_df['genres'].str.contains(selected_genre, na=False)]
        if search_keyword:
            filtered_df = filtered_df[filtered_df['title'].str.contains(search_keyword, case=False, na=False)]
            
        st.write(f"Showing **{len(filtered_df)}** movies matching filters:")
        
        # Display list of matching movies in a clean paginated or sample layout
        if len(filtered_df) > 0:
            sample_size = min(30, len(filtered_df))
            sampled_df = filtered_df.sample(sample_size, random_state=42) if len(filtered_df) > sample_size else filtered_df
            
            sampled_df['parsed_year'] = sampled_df['title'].str.extract(r'\((\d{4})\)')
            
            # Render a list/grid of discovery movies
            col_disc_list = st.columns(3)
            sampled_movies_list = list(sampled_df["title"].values)
            
            for idx, movie_title in enumerate(sampled_movies_list):
                col_target = col_disc_list[idx % 3]
                with col_target:
                    year_val = sampled_df.iloc[idx]["parsed_year"]
                    genre_val = ", ".join(sampled_df.iloc[idx]["genres"].split("|")[:2])
                    
                    st.markdown(
                        f"""
                        <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); padding: 12px; border-radius: 12px; margin-bottom: 10px;">
                            <span style="color:#ffffff; font-weight:600; font-size:0.95rem;">{movie_title}</span><br>
                            <span style="font-size:0.75rem; color:#94a3b8;">📅 {year_val} | 🏷️ {genre_val}</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # Add simple select button that sets session state and reruns
                    if st.button("🚀 Recommend This", key=f"btn_disc_{idx}"):
                        st.session_state["selected_movie"] = movie_title
                        st.session_state["recommendation_triggered"] = True
                        st.rerun()
        else:
            st.warning("No movies match your search query. Try another keyword or genre.")
            
    # ------------------ TAB 3: SYSTEM INSIGHTS ------------------
    with tab3:
        st.markdown("<h3 style='margin-bottom:15px; color:#ffffff;'>📊 Recommendation System Insights</h3>", unsafe_allow_html=True)
        
        # Top level metrics
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.metric("Total Movies in Database", f"{len(movies):,}")
        with col_m2:
            # unique genres calculation
            flat_genres = [g for sublist in movies['genres'].str.split('|').dropna() for g in sublist]
            num_unique_genres = len(set(flat_genres))
            st.metric("Unique Genres", num_unique_genres)
        with col_m3:
            # Parse release years
            movies['year'] = pd.to_numeric(movies['title'].str.extract(r'\((\d{4})\)')[0], errors='coerce')
            min_year = int(movies['year'].min()) if not pd.isna(movies['year'].min()) else 1900
            max_year = int(movies['year'].max()) if not pd.isna(movies['year'].max()) else 2026
            st.metric("Timeline Span", f"{min_year} - {max_year}")
            
        st.write("")
        
        col_chart_1, col_chart_2 = st.columns(2)
        with col_chart_1:
            st.markdown("<h4 style='color:#ffffff; margin-bottom:10px;'>🏷️ Genre Distribution</h4>", unsafe_allow_html=True)
            genre_counts = pd.Series(flat_genres).value_counts()
            st.bar_chart(genre_counts)
        with col_chart_2:
            st.markdown("<h4 style='color:#ffffff; margin-bottom:10px;'>📅 Releases Over Time</h4>", unsafe_allow_html=True)
            year_counts = movies['year'].dropna().value_counts().sort_index()
            st.line_chart(year_counts)
            
        st.divider()
        
        # Mathematical / Algorithm explanation (EXCELLENT for resume!)
        st.markdown("<h3 style='color:#ffffff; margin-bottom:15px; font-family:Outfit;'>💻 How the Recommendation Engine Works</h3>", unsafe_allow_html=True)
        
        col_alg_1, col_alg_2 = st.columns([3, 2])
        with col_alg_1:
            st.markdown(
                """
                The movie recommendation engine utilizes **Content-Based Filtering** based on text data features. 
                
                #### Key Mathematical Concepts:
                1. **Bag of Words / Vectorization**:
                   Movies are represented by tags, which combine titles, genres, and potentially other metadata (like cast, keywords, or crew). We create a vector space model where every unique tag represents a dimension, and each movie is a vector containing token counts or TF-IDF weights.
                   
                2. **Cosine Similarity**:
                   To measure how "similar" two movies are in this high-dimensional space, we compute the cosine of the angle between their vector representations. The cosine similarity ranges from **0** (completely orthogonal/dissimilar) to **1** (identical directions/highly similar).
                   
                   Mathematically, cosine similarity is defined as:
                """
            )
            # LaTeX formula
            st.latex(r"\text{Similarity}(A, B) = \cos(\theta) = \frac{A \cdot B}{\|A\| \|B\|} = \frac{\sum_{i=1}^{n} A_i B_i}{\sqrt{\sum_{i=1}^{n} A_i^2} \sqrt{\sum_{i=1}^{n} B_i^2}}")
            
            st.markdown(
                """
                3. **Recommendation Ranking**:
                   When you query a movie, the model locates its vector index, grabs its precomputed cosine similarity values against all other movies in the corpus, sorts them in descending order, and displays the top indices.
                """
            )
        with col_alg_2:
            st.markdown("<h5 style='color:#a5b4fc; margin-bottom:10px;'>🔧 Technology Stack</h5>", unsafe_allow_html=True)
            st.markdown(
                """
                * **Frontend Framework**: [Streamlit](https://streamlit.io/) (Python Web App)
                * **Backend / Computation**: [NumPy](https://numpy.org/) & [Pandas](https://pandas.pydata.org/)
                * **Vectorization / ML**: Scikit-Learn (TF-IDF Vectorizer / CountVectorizer)
                * **Model Serialization**: Python Pickle
                * **Rich Imagery**: The Movie Database (TMDB) REST API
                """
            )
            
            # Show a mock snippet of python recommendation code
            st.markdown("<h5 style='color:#a5b4fc; margin-top:20px; margin-bottom:10px;'>📝 Core Recommendation Code</h5>", unsafe_allow_html=True)
            st.code(
                """
def recommend(movie_title, num_rec=5):
    # Locate movie index
    index = movies[movies["title"] == movie_title].index[0]
    
    # Get similarity array for this index
    distances = similarity[index]
    
    # Sort indexes based on similarity scores
    sorted_scores = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )
    
    # Return titles corresponding to top N scores (skip [0])
    return [movies.iloc[i[0]].title for i in sorted_scores[1:num_rec+1]]
                """,
                language="python"
            )
            
    