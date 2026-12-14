"""Manage movies and shows (admin)  |  Owner: Asfa

Add / remove movies and shows with validation, saved in the JSON files.
"""
from datetime import datetime

import streamlit as st

from data import file_manager as fm
from models.movie import Movie


class CatalogError(Exception):
    """Raised with a clear message when an admin action is not allowed."""


def add_movie(title, duration, language, base_price):
    title, language = title.strip(), language.strip()
    if not title or not language:
        raise CatalogError("Title and language are required.")
    if duration <= 0 or base_price <= 0:
        raise CatalogError("Duration and price must be greater than zero.")
    movies = fm.load_json(fm.MOVIES_FILE)
    if any(m["title"].lower() == title.lower() and m["language"].lower() == language.lower()
           for m in movies):
        raise CatalogError("This movie already exists.")
    new_id = max((m["movie_id"] for m in movies), default=0) + 1
    movie = Movie(new_id, title, int(duration), language, float(base_price))
    movies.append(movie.to_dict())
    fm.save_json(fm.MOVIES_FILE, movies)
    return movie


def remove_movie(movie_id):
    shows = fm.load_json(fm.SHOWS_FILE)
    if any(s["movie_id"] == movie_id for s in shows):
        raise CatalogError("This movie still has shows. Remove its shows first.")
    movies = fm.load_json(fm.MOVIES_FILE)
    kept = [m for m in movies if m["movie_id"] != movie_id]
    if len(kept) == len(movies):
        raise CatalogError("Movie not found.")
    fm.save_json(fm.MOVIES_FILE, kept)


def add_show(movie_id, date, time, hall):
    hall = hall.strip()
    if not hall:
        raise CatalogError("Hall name is required.")
    try:
        datetime.strptime(date, "%Y-%m-%d")
        datetime.strptime(time, "%H:%M")
    except ValueError:
        raise CatalogError("Date must be YYYY-MM-DD and time must be HH:MM.")
    if not any(m["movie_id"] == movie_id for m in fm.load_json(fm.MOVIES_FILE)):
        raise CatalogError("Movie not found.")
    shows = fm.load_json(fm.SHOWS_FILE)
    if any(s["date"] == date and s["time"] == time and s["hall"].lower() == hall.lower()
           for s in shows):
        raise CatalogError("That hall is already booked for this date and time.")
    new_id = max((s["show_id"] for s in shows), default=0) + 1
    show = {"show_id": new_id, "movie_id": movie_id, "date": date, "time": time, "hall": hall}
    shows.append(show)
    fm.save_json(fm.SHOWS_FILE, shows)
    return show


def remove_show(show_id):
    if fm.get_booked_seats(show_id):
        raise CatalogError("This show already has bookings and cannot be removed.")
    shows = fm.load_json(fm.SHOWS_FILE)
    kept = [s for s in shows if s["show_id"] != show_id]
    if len(kept) == len(shows):
        raise CatalogError("Show not found.")
    fm.save_json(fm.SHOWS_FILE, kept)


# ---------------- Streamlit tab ----------------
def _flash(kind, message):
    st.session_state["flash"] = (kind, message)
    st.rerun()


def render_manage_tab():
    st.subheader("🎞️ Manage movies and shows")
    if "flash" in st.session_state:
        kind, message = st.session_state.pop("flash")
        (st.success if kind == "success" else st.error)(message)

    movies = fm.load_movies()
    shows = fm.load_shows()
    titles = {m.movie_id: m.title for m in movies}

    with st.expander("➕ Add a movie"):
        with st.form("add_movie", clear_on_submit=True):
            title = st.text_input("Title")
            language = st.text_input("Language", value="English")
            duration = st.number_input("Duration (minutes)", min_value=1, value=120)
            price = st.number_input("Regular seat price (Rs.)", min_value=1, value=800)
            if st.form_submit_button("Add movie"):
                try:
                    add_movie(title, duration, language, price)
                    _flash("success", f"Movie '{title}' added.")
                except CatalogError as e:
                    _flash("error", str(e))

    with st.expander("➕ Add a show"):
        if not movies:
            st.info("Add a movie first.")
        else:
            with st.form("add_show", clear_on_submit=True):
                movie = st.selectbox("Movie", movies, format_func=lambda m: m.title)
                date = st.date_input("Date")
                time = st.time_input("Time")
                hall = st.text_input("Hall", value="Hall 1")
                if st.form_submit_button("Add show"):
                    try:
                        add_show(movie.movie_id, date.isoformat(), time.strftime("%H:%M"), hall)
                        _flash("success", "Show added.")
                    except CatalogError as e:
                        _flash("error", str(e))

    st.markdown("**Movies**")
    st.dataframe([{"ID": m.movie_id, "Title": m.title, "Language": m.language,
                   "Minutes": m.duration, "Price (Rs.)": m.base_price} for m in movies],
                 hide_index=True)
    if movies:
        col1, col2 = st.columns([3, 1])
        to_remove = col1.selectbox("Remove movie", movies, format_func=lambda m: m.title,
                                   key="rm_movie")
        if col2.button("Remove", key="rm_movie_btn"):
            try:
                remove_movie(to_remove.movie_id)
                _flash("success", f"Movie '{to_remove.title}' removed.")
            except CatalogError as e:
                _flash("error", str(e))

    st.markdown("**Shows**")
    st.dataframe([{"ID": s.show_id, "Movie": titles[s.movie.movie_id], "Date": s.date,
                   "Time": s.time, "Hall": s.hall, "Seats left": s.available_count()}
                  for s in shows], hide_index=True)
    if shows:
        col1, col2 = st.columns([3, 1])
        to_remove = col1.selectbox(
            "Remove show", shows, key="rm_show",
            format_func=lambda s: f"{s.movie.title} | {s.label()}")
        if col2.button("Remove", key="rm_show_btn"):
            try:
                remove_show(to_remove.show_id)
                _flash("success", "Show removed.")
            except CatalogError as e:
                _flash("error", str(e))
