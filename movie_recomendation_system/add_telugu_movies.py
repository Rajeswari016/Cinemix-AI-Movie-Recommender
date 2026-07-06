import pickle
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def main():
    print("--- Telugu Movies Data Integrator ---")
    
    # 1. Load existing movies dataframe
    try:
        movies_df = pickle.load(open("movies.pkl", "rb"))
        print(f"Loaded existing movies.pkl with {len(movies_df)} movies.")
    except Exception as e:
        print(f"Error loading movies.pkl: {e}. Attempting load from movies.csv...")
        try:
            movies_df = pd.read_csv("movies.csv")
            print(f"Loaded movies.csv with {len(movies_df)} movies.")
        except Exception as csv_err:
            print(f"Failed to load movies.csv: {csv_err}")
            return

    # 2. Define Telugu movies to add
    # We include 'Telugu' as a custom tag to group regional matches during similarity ranking!
    telugu_movies = [
        {"movieId": 990001, "title": "RRR (2022)", "genres": "Action|Adventure|Drama|Telugu"},
        {"movieId": 990002, "title": "Baahubali: The Beginning (2015)", "genres": "Action|Adventure|Fantasy|Telugu"},
        {"movieId": 990003, "title": "Baahubali 2: The Conclusion (2017)", "genres": "Action|Adventure|Fantasy|Telugu"},
        {"movieId": 990004, "title": "Pushpa: The Rise - Part 1 (2021)", "genres": "Action|Drama|Thriller|Telugu"},
        {"movieId": 990005, "title": "Ala Vaikunthapurramuloo (2020)", "genres": "Action|Comedy|Drama|Telugu"},
        {"movieId": 990006, "title": "Kalki 2898 AD (2024)", "genres": "Action|Sci-Fi|Adventure|Telugu"},
        {"movieId": 990007, "title": "Eega (2012)", "genres": "Action|Comedy|Fantasy|Telugu"},
        {"movieId": 990008, "title": "Arjun Reddy (2017)", "genres": "Drama|Romance|Telugu"},
        {"movieId": 990009, "title": "Mahanati (2018)", "genres": "Drama|History|Telugu"},
        {"movieId": 990010, "title": "Jersey (2019)", "genres": "Drama|Telugu"},
        {"movieId": 990011, "title": "Sita Ramam (2022)", "genres": "Drama|Romance|Telugu"},
        {"movieId": 990012, "title": "Magadheera (2009)", "genres": "Action|Adventure|Fantasy|Romance|Telugu"},
        {"movieId": 990013, "title": "Devara: Part 1 (2024)", "genres": "Action|Drama|Thriller|Telugu"},
        {"movieId": 990014, "title": "Kantara (2022)", "genres": "Action|Adventure|Drama|Telugu"},
        {"movieId": 990015, "title": "Pushpa 2: The Rule (2024)", "genres": "Action|Drama|Thriller|Telugu"}
    ]

    telugu_df = pd.DataFrame(telugu_movies)

    # Clean up existing movies if they already contain any of these titles to prevent duplicates
    existing_titles = telugu_df["title"].tolist()
    movies_df = movies_df[~movies_df["title"].isin(existing_titles)]

    # Prepend Telugu movies to the beginning of the DataFrame
    # This ensures they fall within the top 3000 range of the similarity matrix!
    updated_movies_df = pd.concat([telugu_df, movies_df], ignore_index=True)
    print(f"Prepended {len(telugu_df)} Telugu movies. Total records: {len(updated_movies_df)}")

    # 3. Re-calculate similarity matrix for the top 3000 movies
    top_n = 3000
    subset_df = updated_movies_df.head(top_n).copy()

    # Replace '|' with space for vectorizer
    subset_df["tags"] = subset_df["genres"].apply(lambda x: str(x).replace("|", " "))

    print("Vectorizing movie tags (using genres and regional keywords)...")
    cv = CountVectorizer(stop_words="english")
    vector = cv.fit_transform(subset_df["tags"]).toarray()

    print("Re-computing Cosine Similarity matrix...")
    similarity_matrix = cosine_similarity(vector)

    # 4. Save updated files back to disk
    pickle.dump(updated_movies_df, open("movies.pkl", "wb"))
    pickle.dump(similarity_matrix, open("similarity.pkl", "wb"))

    print("SUCCESS: movies.pkl and similarity.pkl updated successfully!")

if __name__ == "__main__":
    main()
