"""Customer class  |  Owner: Noor"""


class Customer:
    def __init__(self, name, contact):
        self.name = name.strip()
        self.contact = contact.strip()

    def is_valid(self):
        """A customer needs a name and a contact number/email."""
        return bool(self.name) and bool(self.contact)

    def to_dict(self):
        return {"name": self.name, "contact": self.contact}
