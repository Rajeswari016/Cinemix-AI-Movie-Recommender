# Cinemix - Premium AI Movie Recommendation System

Cinemix is a state-of-the-art, full-stack Movie Recommendation System featuring a responsive, glassmorphic web application. The recommendation engine utilizes content-based filtering powered by **Cosine Similarity** to match movies by genres and regional settings.

The project connects a high-performance Python backend (FastAPI) with a sleek, modern HTML5/CSS3/JavaScript frontend and integrates with **The Movie Database (TMDB) API** to fetch high-resolution posters, backdrops, real-time ratings, and plot synopses.

---

## 🌟 Key Features

* **AI-Powered Recommendations**: Computes cosine similarities between movies based on vectorized genre tags.
* **Instant Search Autocomplete**: As-you-type search suggestions with instant title and metadata matching.
* **Telugu & Regional Movie Clustering**: Custom tag engineering that clusters regional cinema (e.g., *RRR*, *Baahubali*, *Pushpa*, *Devara*) together first before matching other global blockbusters.
* **Interactive Movie Modals**: Clicking any movie opens a modal with high-res backdrops, TMDB overview text, rating stats, and direct links to TMDB.
* **Interactive Data Analytics**: Built-in dashboard visualizing the movie catalog's genre distribution and release years timeline using **Chart.js**.
* **Dual Interface**: Includes both the custom premium web application (FastAPI) and an alternative data dashboard (Streamlit).
* **High Performance**: Optimized using FastAPI's lifespan handlers to load heavy serialized pickles into memory exactly once, reducing CPU and RAM load by 3x.

---

## 🛠️ Technology Stack

* **Backend**: Python 3.12, FastAPI, Uvicorn
* **Data Processing & ML**: Pandas, NumPy, Scikit-Learn (CountVectorizer, Cosine Similarity)
* **Frontend**: HTML5, Vanilla CSS3 (Glassmorphic variables, flexbox/grid layouts), JavaScript ES6 (async fetches, lazy queries)
* **Visual Data**: TMDB REST API (for movie posters & backdrops), Chart.js (for data graphs)

---

## 📐 How it Works: Cosine Similarity

The recommender converts movie metadata (genres) into numerical vectors using a Bag of Words representation. To measure the similarity between two movies, it calculates the cosine of the angle between their vector representations:

$$\text{Similarity}(A, B) = \cos(\theta) = \frac{A \cdot B}{\|A\| \|B\|} = \frac{\sum_{i=1}^{n} A_i B_i}{\sqrt{\sum_{i=1}^{n} A_i^2} \sqrt{\sum_{i=1}^{n} B_i^2}}$$

* A similarity score close to **1.0** indicates movies with highly overlapping genre tags.
* A score close to **0.0** indicates completely dissimilar films.

---

## 🚀 Quick Start & Installation

### 1. Clone this repository
```bash
git clone https://github.com/YOUR_USERNAME/Cinemix-AI-Movie-Recommender.git
cd Cinemix-AI-Movie-Recommender
```

### 2. Install Dependencies
```bash
pip install pandas numpy scikit-learn requests fastapi uvicorn streamlit
```

### 3. Run the Premium Web App (FastAPI)
Run the following command to start the FastAPI server. It will automatically load the model files and **pop open your web browser** to the application home page:
```bash
python server.py
```
If your browser doesn't open automatically, navigate to **[http://127.0.0.1:8000](http://127.0.0.1:8000)**.

### 4. Run the Streamlit Dashboard (Alternative)
To check out the alternative Streamlit dashboard, run:
```bash
streamlit run app.py
```
Navigate to **`http://localhost:8501`**.

---

## 📁 Project Structure

* `server.py` - FastAPI backend endpoints, static directories routing, and data loaders.
* `add_telugu_movies.py` - Script to inject Telugu movies and re-calculate the similarity pickles.
* `app.py` - Alternate Streamlit dashboard implementation.
* `static/` - Frontend directory containing static assets:
  * `index.html` - App structure, layout tabs, and modal templates.
  * `style.css` - Custom responsive glassmorphic stylesheets.
  * `app.js` - Search input listeners, autocomplete box, TMDB API fetches, and ChartJS code.
* `movies.pkl` - Serialized pandas DataFrame containing movies catalog.
* `similarity.pkl` - Serialized pre-computed $3000 \times 3000$ Cosine Similarity matrix.
