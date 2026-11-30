# tools.py
# Author: Zenobia Thomas

import database


class SpokewellTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for.

        Args:
            None.
        """
        return [
            self.look_up_repair,
            self.look_up_part,
            self.file_change,
            self.check_request,
        ]

    def look_up_repair(self, ticket_id):
        """Look up the status of a bike repair.

        Args:
            ticket_id: The repair ticket ID, like R200.
        """
        for word in self.words(ticket_id).split():
            repair = database.find_repair(self.db_file, word.upper())
            if repair is not None:
                return f"Repair {repair['ticket_id']} is {repair['status']}."
        return "No repair with that ID was found."

    def look_up_part(self, name):
        """Check the stock and price of a bike part.

        Args:
            name: The bike part name.
        """
        for part_name in database.part_names(self.db_file):
            if self.words(part_name) in self.words(name):
                part = database.find_part(self.db_file, part_name)
                stock = part["stock"]
                return f"We have {stock} of the {part_name} in stock, at ${part['price']:.2f}."
        return "That part was not found."

    def file_change(self, ticket_id, new_value):
        """Request a new pickup date.

        Args:
            ticket_id: The repair ticket ID.
            new_value: The new pickup date.
        """
        ticket_id = ticket_id.upper()
        if database.find_repair(self.db_file, ticket_id) is None:
            return "No repair with that ID was found."
        number = database.add_change_request(self.db_file, ticket_id, new_value)
        return (
            f"Request {number} was sent to staff. The pickup date has not changed yet."
        )

    def check_request(self, number):
        """Check the status of a pickup date change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        ticket_id = request["ticket_id"]
        if request["status"] == "waiting":
            return f"Request {number} for repair {ticket_id} is waiting for staff."
        return f"Request {number} for repair {ticket_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request before running it."""

        if name == "look_up_repair":
            ticket_id = self.clean(arguments, "ticket_id")
            if ticket_id == "":
                return "The repair ticket ID is missing. Ask the customer for it."
            if not self.customer_said(history, ticket_id):
                return (
                    "The customer has not given that repair ticket ID. Ask them for it."
                )
            return self.look_up_repair(ticket_id)

        if name == "look_up_part":
            part = self.clean(arguments, "name")
            if part == "":
                return "The part is missing. Ask the customer which part."
            if not self.customer_said(history, part):
                return "The customer has not given that part name."
            return self.look_up_part(part)

        if name == "file_change":
            ticket_id = self.clean(arguments, "ticket_id")
            new_value = self.clean(arguments, "new_value")
            if ticket_id == "" or new_value == "":
                return "The repair ticket ID and the new pickup date are both needed."
            if not self.customer_said(history, ticket_id):
                return "The customer has not given that repair ticket ID."
            if not self.customer_said(history, new_value):
                return "The customer has not given that pickup date."
            return self.file_change(ticket_id, new_value)

        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return "The customer has not given that request number."
            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
