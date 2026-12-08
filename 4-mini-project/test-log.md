# Movie Recommendation Assistant – Test Log

## Testing Environment
- Application: Movie Recommendation Assistant
- Framework: Streamlit
- AI Provider: Groq API
- Model: openai/gpt-oss-20b
- Dataset: movies.csv (150 movies)

## Test Results

| Test No. | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| 1 | Romantic and emotional mood | Recommend suitable romantic movies | Generated recommendations successfully | PASS |
| 2 | Thriller and suspense mood | Recommend suitable thriller movies | Generated suitable recommendations | PASS |
| 3 | Hindi language selection | Recommend only Hindi movies | Language filtering worked correctly | PASS |
| 4 | Exclude watched movie | Excluded Jurassic Park | Watched movie was not recommended | PASS |
| 5 | Unusual mood input | Interpret nostalgic mood | Generated recommendations successfully | PASS |
| 6 | Favourite movies outside catalogue | Still recommend from available CSV movies | Generated recommendations successfully | PASS |

## Prompt Improvement

The recommendation prompt was improved to:
- Restrict recommendations to movies in the candidate list.
- Prevent already-watched movies from being recommended.
- Provide reasons for each recommendation.
- Explain connections to the user's favourite movies.
- Avoid spoilers beyond the supplied plot summaries.

## Responsible AI Checks

- Recommendations are restricted to the uploaded movie catalogue.
- Movie information is taken from the CSV dataset.
- The application does not intentionally introduce outside movie titles.
- Recommendations are checked against the candidate list.
- The application avoids revealing spoilers beyond the supplied plot summaries.

## Conclusion

The application successfully completed all six tests performed. Mood-based recommendations, language filtering, watched-movie exclusion and handling of unusual inputs worked as expected.