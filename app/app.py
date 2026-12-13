"""Netflix Content Explorer: Streamlit app for Synent Internship Task 3 (Netflix EDA)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Netflix Content Explorer", page_icon="🎬", layout="wide")

_HERE = Path(__file__).resolve().parent
# look for data/ next to app.py, or one folder up (e.g. project/app/app.py + project/data/)
DATA_DIR = next((d for d in (_HERE / "data", _HERE.parent / "data") if d.exists()), _HERE / "data")
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
TEXT_COLS = ["type", "title", "director", "cast", "country", "rating", "duration", "listed_in", "description"]


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load and (idempotently) clean the Netflix titles data."""
    f = DATA_DIR / "netflix_titles_cleaned.csv"
    if not f.exists():
        f = DATA_DIR / "netflix_titles.csv"
    if not f.exists():
        raise FileNotFoundError(f"Could not find netflix_titles_cleaned.csv or netflix_titles.csv in {DATA_DIR}")
    df = pd.read_csv(f)
    for c in TEXT_COLS:
        df[c] = df[c].astype("string").str.strip().astype(object)
    for c in ["director", "cast", "country", "rating", "duration"]:
        df[c] = df[c].fillna("Not Available")
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    # a few rows store the movie runtime in the rating column
    wrong = df["rating"].str.contains(r"^\d+\s*min$", case=False, na=False)
    df.loc[wrong, "duration"] = df.loc[wrong, "rating"]
    df.loc[wrong, "rating"] = "Not Available"
    df["year_added"] = df["date_added"].dt.year
    df["month_added"] = df["date_added"].dt.month_name()
    df["duration_value"] = pd.to_numeric(df["duration"].str.extract(r"(\d+)")[0], errors="coerce")
    return df


def explode_counts(series: pd.Series, top: int = 10) -> pd.DataFrame:
    s = series[series != "Not Available"].str.split(",").explode().str.strip()
    out = s.value_counts().head(top).rename_axis("name").reset_index(name="titles")
    return out.sort_values("titles")


df = load_data()

# ---------------------------------------------------------------- sidebar filters
st.sidebar.title("🎬 Filters")
types = st.sidebar.multiselect("Content type", sorted(df["type"].unique()), default=sorted(df["type"].unique()))
ymin, ymax = int(df["year_added"].min()), int(df["year_added"].max())
year_range = st.sidebar.slider("Year added to Netflix", ymin, ymax, (ymin, ymax))
ratings = sorted(df["rating"].unique())
sel_ratings = st.sidebar.multiselect("Maturity rating", ratings, default=ratings)
top_countries = ["All"] + explode_counts(df["country"], 40)["name"].tolist()[::-1]
country = st.sidebar.selectbox("Country (any listed)", top_countries)

mask = df["type"].isin(types) & df["rating"].isin(sel_ratings)
yr = df["year_added"].between(*year_range)
if year_range == (ymin, ymax):          # keep the few titles with no date when nothing is filtered
    yr |= df["year_added"].isna()
mask &= yr
if country != "All":
    mask &= df["country"].str.contains(country, regex=False)
f = df[mask]

# ---------------------------------------------------------------- header + KPIs
st.title("🎬 Netflix Content Explorer")
st.caption("Synent Internship Task 3 · EDA of 8,807 Netflix titles (data up to September 2021) · by Chandika Ganewatte")

if f.empty:
    st.warning("No titles match these filters. Try widening them.")
    st.stop()

movies = f[f["type"] == "Movie"]
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Titles", f"{len(f):,}")
k2.metric("Movies", f"{len(movies):,}")
k3.metric("TV Shows", f"{(f['type'] == 'TV Show').sum():,}")
k4.metric("Movie share", f"{len(movies) / len(f) * 100:.1f}%")
k5.metric("Avg movie length", f"{movies['duration_value'].mean():.0f} min" if len(movies) else "n/a")

tab_trends, tab_content, tab_explore = st.tabs(["📈 Trends", "🌍 Content mix", "🔎 Explore titles"])

# ---------------------------------------------------------------- trends
with tab_trends:
    c1, c2 = st.columns(2)
    by_year = f.dropna(subset=["year_added"]).groupby(["year_added", "type"]).size().reset_index(name="titles")
    fig = px.line(by_year, x="year_added", y="titles", color="type", markers=True,
                  title="Titles added per year (2021 is a partial year)")
    c1.plotly_chart(fig, width="stretch")

    month = f["month_added"].value_counts().reindex(MONTHS).reset_index()
    month.columns = ["month", "titles"]
    c2.plotly_chart(px.bar(month, x="month", y="titles", title="Titles added by calendar month"),
                    width="stretch")

    c3, c4 = st.columns(2)
    c3.plotly_chart(px.histogram(f, x="release_year", color="type", nbins=60, title="Titles by release year"),
                    width="stretch")
    gap = (f["year_added"] - f["release_year"]).dropna().clip(upper=20)
    c4.plotly_chart(px.histogram(gap, nbins=21, title="Years between release and Netflix addition (capped at 20)",
                                 labels={"value": "years"}).update_layout(showlegend=False),
                    width="stretch")

# ---------------------------------------------------------------- content
with tab_content:
    c1, c2 = st.columns(2)
    c1.plotly_chart(px.bar(explode_counts(f["country"]), x="titles", y="name", orientation="h",
                           title="Top 10 countries (co-productions count for each country)"),
                    width="stretch")
    c2.plotly_chart(px.bar(explode_counts(f["listed_in"]), x="titles", y="name", orientation="h",
                           title="Top 10 genres"), width="stretch")

    c3, c4 = st.columns(2)
    rating = f[f["rating"] != "Not Available"]["rating"].value_counts().reset_index()
    rating.columns = ["rating", "titles"]
    c3.plotly_chart(px.bar(rating, x="titles", y="rating", orientation="h", title="Maturity ratings")
                    .update_yaxes(autorange="reversed"), width="stretch")
    if len(movies):
        c4.plotly_chart(px.histogram(movies, x="duration_value", nbins=30, title="Movie duration (minutes)"),
                        width="stretch")

# ---------------------------------------------------------------- explore
with tab_explore:
    q = st.text_input("Search title, cast or director")
    view = f
    if q:
        m = (f["title"].str.contains(q, case=False, regex=False)
             | f["cast"].str.contains(q, case=False, regex=False)
             | f["director"].str.contains(q, case=False, regex=False))
        view = f[m]
    cols = ["title", "type", "release_year", "year_added", "rating", "duration", "country", "listed_in"]
    st.write(f"{len(view):,} titles")
    st.dataframe(view[cols], width="stretch", hide_index=True)
    st.download_button("⬇️ Download filtered data (CSV)", view.to_csv(index=False).encode("utf-8"),
                       "netflix_filtered.csv", "text/csv")
