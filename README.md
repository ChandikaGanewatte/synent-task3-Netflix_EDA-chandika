# Netflix Data Analysis (EDA) – Synent Internship Task 3

**Author:** Chandika Ganewatte

## Problem Statement
Identify trends and patterns in the Netflix catalogue: what it contains, how it has grown, where content comes from, and how its features relate.

## Dataset
- **Source:** Kaggle – *Netflix Movies and TV Shows* (`netflix_titles.csv`)
- 8,807 titles × 12 columns (type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description)
- Covers titles added up to September 2021
- `data/netflix_titles_cleaned.csv` is the cleaned output of the notebook

## Approach
1. **Cleaning:** trimmed whitespace, filled missing director/cast/country/rating/duration with "Not Available", converted `date_added` to datetime, fixed 3 rows where the runtime was stored in `rating`, and engineered `year_added`, `month_added`, `years_to_add`, `duration_minutes` and `duration_seasons`.
2. **Summary statistics:** content mix, release years, movie runtimes, TV seasons.
3. **Correlation analysis:** heatmap of numeric movie features.
4. **Trend identification:** additions per year (movies vs TV), movie length over time, monthly seasonality, release-to-addition gap, top countries and genres.

## Key Results
- 69.6% of titles are movies, 30.4% are TV shows.
- Yearly additions peaked in 2019 (2,016); 2021 is a partial year.
- TV's share of yearly additions rose from 25.0% (2018) to 33.7% (2021).
- Median title is added 1 year after release; 63% within 2 years.
- TV-MA (36.4%) and TV-14 (24.5%) dominate ratings.
- The US leads (3,690 titles), followed by India, the UK, Canada and France.
- 67% of TV shows have just one season.
- All numeric correlations are weak (|r| ≤ 0.21).

## How to Run
```bash
pip install pandas numpy matplotlib seaborn jupyter
jupyter notebook Netflix_EDA_Synent_Internship.ipynb
```

## Limitations
Data ends September 2021; director and country have missing values; country and genre counts are mentions (titles can list several); there is no viewership data.

## Deploy_Link
https://synent-task3-netflixeda-chandika-d3hp9bqjw2tzx2veydy7qr.streamlit.app/
