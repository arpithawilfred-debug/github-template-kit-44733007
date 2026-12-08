
import os
import json
import re
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Movie Recommendation Assistant",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Recommendation Assistant")
st.write(
    "Discover movies that match your mood and your favourite films!"
)

MODEL = "openai/gpt-oss-20b"

REQUIRED_COLUMNS = [
    "movie_id",
    "title",
    "language",
    "genres",
    "year",
    "rating",
    "plot"
]


# --------------------------------------------------
# 2. LOAD API KEY AND GROQ CLIENT
# --------------------------------------------------

load_dotenv()


def get_api_key():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GROQ_API_KEY"]
        except Exception:
            pass

    return api_key


def get_groq_client():
    api_key = get_api_key()

    if not api_key:
        st.error(
            "Groq API key not found. Please check your .env file."
        )
        return None

    return Groq(api_key=api_key)


# --------------------------------------------------
# 3. LOAD PROMPT FILES
# --------------------------------------------------

def load_prompt(filename):
    prompt_path = Path("prompts") / filename

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {filename}"
        )

    return prompt_path.read_text(encoding="utf-8")


# --------------------------------------------------
# 4. VALIDATE MOVIE DATASET
# --------------------------------------------------

def validate_dataset(df):

    if df.empty:
        return False, "The uploaded CSV file is empty."

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        return False, (
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    df = df.dropna(subset=REQUIRED_COLUMNS)

    if df.empty:
        return False, "No valid movie records were found."

    return True, "Dataset validated successfully."


# --------------------------------------------------
# 5. EXTRACT JSON FROM AI RESPONSE
# --------------------------------------------------

def extract_json(response):

    response = response.strip()

    response = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response
    )

    return json.loads(response)


# --------------------------------------------------
# 6. MAP USER MOOD TO MOVIE GENRES
# --------------------------------------------------

def map_mood_to_genres(client, mood, available_genres):

    prompt = load_prompt("mood_mapping_prompt.txt")

    user_prompt = f"""
    {prompt}

    Available genres:
    {json.dumps(available_genres)}

    User's mood:
    {mood}

    Return genres only from the available genres.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    result = extract_json(
        response.choices[0].message.content
    )

    selected_genres = result.get("genres", [])

    valid_genres = [
        genre for genre in selected_genres
        if genre in available_genres
    ]

    return valid_genres


# --------------------------------------------------
# 7. FILTER MOVIES USING PANDAS
# --------------------------------------------------

def filter_movies(
    df,
    selected_genres,
    selected_language,
    watched_movies,
    favourite_movies
):

    filtered_df = df.copy()

    if selected_genres:

        filtered_df = filtered_df[
            filtered_df["genres"].apply(
                lambda value: any(
                    genre.lower() in [
                        item.strip().lower()
                        for item in str(value).split("|")
                    ]
                    for genre in selected_genres
                )
            )
        ]

    if selected_language != "Any":

        filtered_df = filtered_df[
            filtered_df["language"].str.lower()
            == selected_language.lower()
        ]

    excluded_movies = watched_movies + favourite_movies

    if excluded_movies:

        excluded_titles = [
            title.strip().lower()
            for title in excluded_movies
        ]

        filtered_df = filtered_df[
            ~filtered_df["title"].str.lower().isin(
                excluded_titles
            )
        ]

    return filtered_df


# --------------------------------------------------
# 8. GENERATE MOVIE RECOMMENDATIONS
# --------------------------------------------------

def get_recommendations(
    client,
    candidates,
    favourite_movies,
    mood
):

    prompt = load_prompt("recommendation_prompt.txt")

    candidate_data = candidates[
        [
            "title",
            "language",
            "genres",
            "year",
            "rating",
            "plot"
        ]
    ].to_dict(orient="records")

    user_prompt = (
    prompt
    .replace("{favourite_movies}", json.dumps(favourite_movies))
    .replace("{mood}", mood)
    .replace("{candidate_movies}", json.dumps(candidate_data))
)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    result = extract_json(
        response.choices[0].message.content
    )

    return result.get("recommendations", [])


# --------------------------------------------------
# 9. DISPLAY RECOMMENDATION CARDS
# --------------------------------------------------

def display_recommendations(recommendations, candidates):

    candidate_lookup = {
        str(row["title"]).strip().casefold(): row
        for _, row in candidates.iterrows()
    }

    valid_recommendations = []
    seen_titles = set()

    for item in recommendations:

        title = str(item.get("title", "")).strip()
        key = title.casefold()

        # Only accept titles present in the candidate CSV.
        if key not in candidate_lookup:
            continue

        if key in seen_titles:
            continue

        seen_titles.add(key)

        valid_recommendations.append(
            (item, candidate_lookup[key])
        )

        if len(valid_recommendations) == 5:
            break

    if not valid_recommendations:
        st.warning(
            "The AI did not return valid recommendations "
            "from the shortlisted movies. Please try again."
        )
        return

    st.subheader("🍿 Your Movie Recommendations")

    for item, movie in valid_recommendations:

        with st.container(border=True):

            st.subheader(f"🎬 {movie['title']}")

            st.write(
                f"**Year:** {int(movie['year'])}  |  "
                f"**Rating:** ⭐ {movie['rating']}/10"
            )

            st.write(f"**Genres:** {movie['genres']}")

            st.write(f"**Why this movie?** {item.get('reason', 'A match for your mood.')}")

            st.write(
                "**Why you may like it:** "
                + item.get(
                    "why_you_may_like_it",
                    "It may match your movie preferences."
                )
            )

            st.caption(f"Plot: {movie['plot']}")


# --------------------------------------------------
# 10. MOVIE CATALOGUE UPLOAD
# --------------------------------------------------

st.sidebar.header("📂 Movie Catalogue")

uploaded_file = st.sidebar.file_uploader(
    "Upload your movies CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

    except Exception as error:
        st.error(f"Could not read the CSV file: {error}")
        st.stop()

else:

    default_path = Path("data/movies.csv")

    if default_path.exists():
        df = pd.read_csv(default_path)

    else:
        st.info("Please upload your movies CSV file to begin.")
        st.stop()


# --------------------------------------------------
# 11. DATASET PREVIEW
# --------------------------------------------------

is_valid, message = validate_dataset(df)

if not is_valid:
    st.error(message)
    st.stop()

df = df.dropna(subset=REQUIRED_COLUMNS).copy()

st.success(message)

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Movies", len(df))

with col2:
    st.metric(
        "Available Languages",
        df["language"].nunique()
    )

with st.expander("📋 Preview Movie Catalogue"):
    st.dataframe(df, use_container_width=True)


# --------------------------------------------------
# 12. USER INPUTS
# --------------------------------------------------

st.divider()
st.subheader("✨ Tell us what you want to watch")

favourite_input = st.text_input(
    "Your favourite movies",
    placeholder="Example: Titanic, Forrest Gump"
)

mood = st.text_input(
    "What is your current mood?",
    placeholder="Example: I want something exciting and thrilling"
)

languages = sorted(
    df["language"].dropna().astype(str).unique().tolist()
)

language_options = ["Any"] + languages

selected_language = st.selectbox(
    "Preferred movie language",
    language_options
)

all_titles = sorted(
    df["title"].dropna().astype(str).unique().tolist()
)

watched_movies = st.multiselect(
    "Exclude movies you have already watched",
    all_titles
)


# --------------------------------------------------
# 13. GENERATE RECOMMENDATIONS
# --------------------------------------------------

if st.button(
    "🎬 Find My Movies",
    type="primary",
    use_container_width=True
):

    if not mood.strip():
        st.warning("Please enter your current mood.")

    elif not favourite_input.strip():
        st.warning("Please enter at least one favourite movie.")

    else:

        favourite_movies = [
            movie.strip()
            for movie in favourite_input.split(",")
            if movie.strip()
        ]

        client = get_groq_client()

        if client is not None:

            try:

                with st.spinner("Understanding your mood..."):

                    all_genres = sorted({
                        genre.strip()
                        for value in df["genres"].dropna()
                        for genre in str(value).split("|")
                        if genre.strip()
                    })

                    mood_genres = map_mood_to_genres(
                        client,
                        mood,
                        all_genres
                    )

                if not mood_genres:
                    st.warning(
                        "No matching genres were identified. "
                        "Please try describing your mood differently."
                    )
                    st.stop()

                st.write(
                    "**Mood-based genres:** "
                    + ", ".join(mood_genres)
                )

                candidates = filter_movies(
                    df,
                    mood_genres,
                    selected_language,
                    watched_movies,
                    favourite_movies
                )

                if candidates.empty:
                    st.warning(
                        "No movies matched your selected mood, "
                        "language and exclusions. Try changing "
                        "your preferences."
                    )
                    st.stop()

                st.info(
                    f"Found {len(candidates)} matching movies "
                    "in your catalogue."
                )

                if len(candidates) < 3:
                    st.warning(
                        "Fewer than 3 movies matched your preferences. "
                        "Showing only the available matches."
                    )

                with st.spinner("Finding your movie recommendations..."):

                    recommendations = get_recommendations(
                        client,
                        candidates,
                        favourite_movies,
                        mood
                    )

                display_recommendations(
                    recommendations,
                    candidates
                )

            except FileNotFoundError as error:
                st.error(str(error))

            except json.JSONDecodeError:
                st.error(
                    "The AI returned an invalid response format. "
                    "Please try again."
                )

            except Exception as error:
                st.error(
                    f"Something went wrong: {error}"
                )


# --------------------------------------------------
# 14. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Movie Recommendation Assistant | "
    "Powered by Streamlit, Pandas and Groq AI"
)
