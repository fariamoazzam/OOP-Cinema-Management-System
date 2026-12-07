"""Movie class  |  Owner: Noor"""


class Movie:
    def __init__(self, movie_id, title, duration, language, base_price):
        self.movie_id = movie_id
        self.title = title
        self.duration = duration      # minutes
        self.language = language
        self.base_price = base_price  # price of a Regular seat

    def to_dict(self):
        return dict(self.__dict__)

    @classmethod
    def from_dict(cls, data):
        return cls(data["movie_id"], data["title"], data["duration"],
                   data["language"], data["base_price"])

    def __str__(self):
        return f"{self.title} ({self.duration} min, {self.language})"
