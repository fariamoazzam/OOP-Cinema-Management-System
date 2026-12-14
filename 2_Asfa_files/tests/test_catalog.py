"""Run from project root:  python asfa/test_catalog.py"""
import os, sys, tempfile, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data import file_manager as fm
from asfa import catalog_manager as cm

tmp = tempfile.mkdtemp()
for name in ("movies.json", "shows.json", "bookings.json"):
    shutil.copy(os.path.join(fm.BASE_DIR, name), tmp)
fm.MOVIES_FILE = os.path.join(tmp, "movies.json")
fm.SHOWS_FILE = os.path.join(tmp, "shows.json")
fm.BOOKINGS_FILE = os.path.join(tmp, "bookings.json")

def fails(fn, *a):
    try:
        fn(*a)
    except cm.CatalogError:
        return True
    return False

m = cm.add_movie("New Film", 100, "English", 900)
assert m.movie_id == 4 and len(fm.load_movies()) == 4
assert fails(cm.add_movie, "new film", 100, "english", 900)       # duplicate
assert fails(cm.add_movie, "", 100, "English", 900)               # empty title
assert fails(cm.add_movie, "Bad", 0, "English", 900)              # bad duration
s = cm.add_show(4, "2026-12-20", "20:00", "Hall 3")
assert s["show_id"] == 5
assert fails(cm.add_show, 4, "2026-12-20", "20:00", "Hall 3")     # hall clash
assert fails(cm.add_show, 4, "20-12-2026", "20:00", "Hall 3")     # bad date
assert fails(cm.add_show, 99, "2026-12-21", "20:00", "Hall 3")    # unknown movie
assert fails(cm.remove_movie, 4)                                  # still has a show
cm.remove_show(5); cm.remove_movie(4)
assert len(fm.load_movies()) == 3
fm.save_json(fm.BOOKINGS_FILE, [{"show_id": 1, "seats": ["A1"]}])
assert fails(cm.remove_show, 1)                                   # has bookings
shutil.rmtree(tmp)
print("Asfa tests passed")
