"""Sales report  |  Owner: Faria (hardest task of Sprint 2)

SalesReport turns the saved bookings into the numbers the admin needs:
revenue, tickets sold, most popular movie and sales per movie / seat type.
"""
import streamlit as st

from data import file_manager
from models.show import Show


class SalesReport:
    def __init__(self, bookings):
        self._bookings = list(bookings)      # protected: read through the methods

    @classmethod
    def from_file(cls):
        return cls(file_manager.load_bookings())

    def booking_count(self):
        return len(self._bookings)

    def total_revenue(self):
        return sum(b["total"] for b in self._bookings)

    def tickets_sold(self):
        return sum(len(b["seats"]) for b in self._bookings)

    def tickets_by_movie(self):
        counts = {}
        for b in self._bookings:
            counts[b["movie"]] = counts.get(b["movie"], 0) + len(b["seats"])
        return counts

    def revenue_by_movie(self):
        revenue = {}
        for b in self._bookings:
            revenue[b["movie"]] = revenue.get(b["movie"], 0) + b["total"]
        return revenue

    def most_popular_movie(self):
        """Return (title, tickets) of the movie with most tickets, or None."""
        counts = self.tickets_by_movie()
        if not counts:
            return None
        title = max(counts, key=counts.get)
        return title, counts[title]

    def tickets_by_seat_type(self):
        counts = {"Regular": 0, "VIP": 0, "Premium": 0}
        for b in self._bookings:
            for seat_id in b["seats"]:
                counts[Show._type_for_row(seat_id[0])] += 1   # row letter -> seat type
        return counts


def render_sales_tab():
    st.subheader("📊 Sales report")
    report = SalesReport.from_file()
    if report.booking_count() == 0:
        st.info("No bookings yet. Make a booking first to see sales.")
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Total revenue", f"Rs. {report.total_revenue():,.0f}")
    c2.metric("Tickets sold", report.tickets_sold())
    c3.metric("Bookings", report.booking_count())

    title, tickets = report.most_popular_movie()
    st.success(f"🏆 Most popular movie: **{title}** ({tickets} tickets)")

    st.markdown("**Revenue per movie (Rs.)**")
    st.bar_chart(report.revenue_by_movie())
    st.markdown("**Tickets per seat type**")
    st.bar_chart(report.tickets_by_seat_type())
