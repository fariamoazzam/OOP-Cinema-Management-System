"""Book Ticket page with the seat map  |  Owner: Team Leader"""
import streamlit as st

from data import file_manager
from models import Customer
from models.booking import Booking, SeatAlreadyBookedError
from models.show import ROWS, SEATS_PER_ROW

st.set_page_config(page_title="Book Ticket", page_icon="🎟️")
st.title("🎟️ Book Your Seats")

ICON = {"Regular": "⬜", "VIP": "🟨", "Premium": "🟪"}
BOOKED, PICKED = "⬛", "✅"

shows = file_manager.load_shows()          # fresh from files on every run
if not shows:
    st.warning("No shows available yet.")
    st.stop()

# 1. choose movie, then show time
titles = sorted({s.movie.title for s in shows})
title = st.selectbox("Movie", titles)
movie_shows = [s for s in shows if s.movie.title == title]
show = st.selectbox("Show time", movie_shows, format_func=lambda s: s.label())

# 2. remember selected seats per show (session state)
state_key = f"selected_{show.show_id}"
selected = st.session_state.setdefault(state_key, [])


def toggle(seat_id):
    chosen = st.session_state[state_key]
    if seat_id in chosen:
        chosen.remove(seat_id)
    else:
        chosen.append(seat_id)


# drop any pick that someone else booked meanwhile
selected[:] = [s for s in selected if not show.seats[s].is_booked]

# 3. seat map
st.subheader("Seat map")
st.caption("⬜ Regular   🟨 VIP   🟪 Premium   ✅ Your pick   ⬛ Booked   |  screen is at the top")
st.markdown("<div style='text-align:center;background:#444;color:#fff;border-radius:6px;"
            "padding:2px'>SCREEN</div>", unsafe_allow_html=True)
for row in ROWS:
    cols = st.columns(SEATS_PER_ROW)
    for i, col in enumerate(cols, start=1):
        seat = show.seats[f"{row}{i}"]
        if seat.is_booked:
            col.button(f"{seat.seat_id}{BOOKED}", key=f"{show.show_id}_{seat.seat_id}", disabled=True)
        else:
            icon = PICKED if seat.seat_id in selected else ICON[seat.seat_type]
            col.button(f"{seat.seat_id}{icon}", key=f"{show.show_id}_{seat.seat_id}",
                       on_click=toggle, args=(seat.seat_id,))

# 4. running total
selected_sorted = sorted(selected)
total = sum(show.get_price(s) for s in selected_sorted)
st.write(f"**Selected:** {', '.join(selected_sorted) or 'none'}")
st.metric("Total price", f"Rs. {total:,.0f}")

# 5. customer details and confirmation
name = st.text_input("Your name")
contact = st.text_input("Phone or email")
payment = st.selectbox("Payment method", ["Cash", "Card", "Mobile wallet"])

if st.button("Confirm booking", type="primary"):
    try:
        booking = Booking(Customer(name, contact), show, selected_sorted, payment)
        record, receipt = booking.confirm()
        st.session_state[state_key] = []
        st.session_state["last_receipt"] = (record["booking_id"], receipt)
        st.rerun()
    except SeatAlreadyBookedError as e:
        st.session_state[state_key] = [s for s in selected_sorted if s not in str(e)]
        st.error(f"{e}. Please choose different seats.")
    except ValueError as e:
        st.error(str(e))

if "last_receipt" in st.session_state:
    booking_id, receipt = st.session_state["last_receipt"]
    st.success(f"Booking confirmed! Your booking ID is {booking_id}")
    st.code(receipt)
    st.download_button("Download receipt", receipt, file_name=f"{booking_id}.txt")
