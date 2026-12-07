"""Main page  |  Owner: Team Leader.  Run with:  streamlit run app.py"""
import streamlit as st
from data import file_manager

st.set_page_config(page_title="Cinema Seat Booking", page_icon="🎬")
st.title("🎬 Cinema Seat Booking System")
st.write("Browse movies, pick your seats on a live seat map and get a ticket receipt.")
st.info("Open **Book Ticket** from the sidebar to start booking.")

movies = file_manager.load_movies()
shows = file_manager.load_shows()
c1, c2, c3 = st.columns(3)
c1.metric("Movies", len(movies))
c2.metric("Shows", len(shows))
c3.metric("Bookings", len(file_manager.load_bookings()))
