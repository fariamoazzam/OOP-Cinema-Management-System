"""Bookings table with search  |  Owner: Noor"""
import streamlit as st

from data import file_manager


def search_bookings(bookings, query="", movie="All"):
    """Filter bookings by text (ID, name or contact) and by movie. Newest first."""
    query = query.strip().lower()
    result = []
    for b in bookings:
        if movie != "All" and b["movie"] != movie:
            continue
        text = f"{b['booking_id']} {b['customer_name']} {b['contact']}".lower()
        if query and query not in text:
            continue
        result.append(b)
    return sorted(result, key=lambda b: b.get("booked_at", ""), reverse=True)


def render_bookings_tab():
    st.subheader("📋 All bookings")
    bookings = file_manager.load_bookings()
    if not bookings:
        st.info("No bookings yet.")
        return

    col1, col2 = st.columns(2)
    query = col1.text_input("Search by booking ID, name or contact")
    movies = ["All"] + sorted({b["movie"] for b in bookings})
    movie = col2.selectbox("Movie", movies)

    found = search_bookings(bookings, query, movie)
    st.caption(f"{len(found)} booking(s) found")
    rows = [{
        "Booking ID": b["booking_id"], "Customer": b["customer_name"],
        "Movie": b["movie"], "Date": b["date"], "Time": b["time"],
        "Seats": ", ".join(b["seats"]), "Total (Rs.)": b["total"],
        "Payment": b["payment_method"],
    } for b in found]
    st.dataframe(rows, hide_index=True)
