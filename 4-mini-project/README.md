# 🎬 Movie Recommendation Assistant

## 1. Project Overview

The Movie Recommendation Assistant is an AI-powered web application that recommends movies based on a user's mood, favourite movies and viewing preferences.

The application combines Pandas-based data filtering with the Groq API to generate personalised movie recommendations from a movie catalogue.

## 2. Problem Statement

Choosing a movie can be difficult when users have different moods and preferences. Traditional recommendation systems may not understand the user's current mood.

This project provides a simple solution by allowing users to enter their favourite movies, describe their mood and select their preferred language.

## 3. Technology Stack

- **Python** – Core programming language
- **Streamlit** – Web application interface
- **Pandas** – Dataset processing and filtering
- **Groq API** – AI-powered mood analysis and recommendations
- **python-dotenv** – Secure API key management

## 4. Dataset

The project uses `movies.csv`, containing 150 movie records.

The dataset includes the following columns:

- movie_id
- title
- language
- genres
- year
- rating
- plot

The genres are stored as pipe-separated values.

The application validates the uploaded CSV and checks for the required columns before processing it.

**Dataset source:** Sample movie catalogue included in the project. Add the actual source or generation method here before submission.

## 5. AI Workflow

The application follows these steps:

1. The user uploads a movie catalogue or uses the default CSV.
2. The user enters favourite movies and describes their current mood.
3. The Groq AI model analyses the mood and maps it to suitable movie genres.
4. Pandas filters the movie catalogue using the selected genres, language and watched-movie exclusions.
5. The shortlisted movie information is sent to the Groq API.
6. The AI generates recommendations with explanations.
7. The application validates the returned titles against the shortlisted movies and displays up to five recommendations.

## 6. AI Model and Prompts

- **AI Provider:** Groq
- **Model:** openai/gpt-oss-20b

Two separate prompt files are used:

- `mood_mapping_prompt.txt` – Maps the user's mood to suitable movie genres.
- `recommendation_prompt.txt` – Generates recommendations and explains why the user should watch each movie.

## 7. Demo

Watch the project walkthrough in the embedded demo below:

<video src="./movie_rec.mp4" controls="controls" style="max-width:100%;">
  Your browser does not support the video tag.
</video>

[Download or open the demo video](./movie_rec.mp4)