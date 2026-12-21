"""
CRUD_Python_Module.py

CS 340 - Project One
A reusable Python module that provides Create, Read, Update, and Delete
(CRUD) operations for the Austin Animal Center (AAC) data stored in MongoDB.

Other scripts (such as the ProjectOneTestScript.ipynb notebook, and later
the Project Two dashboard) import this module and instantiate the
AnimalShelter class to work with the database.
"""

from bson.errors import BSONError
from pymongo import MongoClient
from pymongo.errors import PyMongoError

# Errors the CRUD methods catch and report instead of crashing the caller.
#   PyMongoError: anything the driver or server reports (lost connection,
#                 permission denied, duplicate key, invalid update, ...)
#   BSONError:    a value that cannot be stored in MongoDB, such as a
#                 Python set or a datetime.date (only datetime.datetime is
#                 supported)
DATABASE_ERRORS = (PyMongoError, BSONError)


class AnimalShelter(object):
    """CRUD operations for the Animal collection in MongoDB."""

    def __init__(self, username, password,
                 host="localhost", port=27017,
                 database_name="aac", collection_name="animals",
                 auth_source="admin"):
        """
        Connect to MongoDB and select the database and collection to use.

        :param username: MongoDB account name (e.g., "aacuser")
        :param password: password for that account
        :param host: MongoDB server host name (Codio runs MongoDB locally)
        :param port: MongoDB server port (27017 is MongoDB's default)
        :param database_name: database to use (default "aac")
        :param collection_name: collection to use (default "animals")
        :param auth_source: database where the user account was created.
                            aacuser was created with "use admin", so the
                            default is "admin".
        :raises ConnectionError: if MongoDB cannot be reached or the
                                 username/password is rejected
        """
        try:
            # Passing the credentials as keyword arguments (instead of
            # building a "mongodb://user:pass@host" string) means special
            # characters in the password do not need to be URL-encoded.
            self.client = MongoClient(
                host=host,
                port=port,
                username=username,
                password=password,
                authSource=auth_source,
                serverSelectionTimeoutMS=5000,  # fail fast instead of hanging
            )

            # MongoClient connects lazily, so send a lightweight "ping" now
            # to confirm the server is reachable and the login is valid.
            self.client.admin.command("ping")

            # Select the database and collection this object will work with.
            self.database = self.client[database_name]
            self.collection = self.database[collection_name]

        except PyMongoError as error:
            # Re-raise as a clear, standard exception so callers know the
            # object could not be created.
            raise ConnectionError(
                f"Could not connect to MongoDB at {host}:{port} "
                f"as '{username}': {error}"
            ) from error

    def create(self, data):
        """
        Insert one document into the collection (the "C" in CRUD).

        :param data: dictionary of key/value pairs to insert,
                     e.g. {"name": "Rex", "animal_type": "Dog"}
        :return: True if the document was inserted, otherwise False
        """
        # Validate the input before calling the database.
        if not isinstance(data, dict) or not data:
            print("create() error: data must be a non-empty dictionary.")
            return False

        try:
            # Insert a copy so the caller's dictionary is not modified
            # (insert_one() adds an "_id" field to the dict it receives).
            result = self.collection.insert_one(dict(data))

            # acknowledged is True when the server confirmed the write.
            return result.acknowledged

        except DATABASE_ERRORS as error:
            # Covers duplicate keys, permission problems, lost
            # connections, values MongoDB cannot store, and any other
            # driver error.
            print(f"create() error: {error}")
            return False

    def read(self, query):
        """
        Find documents in the collection that match a query (the "R" in CRUD).

        :param query: dictionary of key/value pairs to match,
                      e.g. {"animal_type": "Dog"}. Use {} to match
                      every document.
        :return: a list of matching documents, or an empty list if the
                 query is invalid, nothing matches, or an error occurs
        """
        # Validate the input before calling the database.
        if not isinstance(query, dict):
            print("read() error: query must be a dictionary.")
            return []

        try:
            # find() returns a cursor (not a list). Converting it with
            # list() walks the cursor and collects every matching document.
            cursor = self.collection.find(query)
            return list(cursor)

        except DATABASE_ERRORS as error:
            print(f"read() error: {error}")
            return []

    def update(self, query, new_values, *, many=True):
        """
        Find documents that match a query and change them (the "U" in CRUD).

        :param query: dictionary of key/value pairs that selects the
                      documents to change, e.g. {"animal_id": "A746874"}.
                      An empty dictionary is rejected so that one mistake
                      cannot change every record in the collection.
        :param new_values: the changes to make, written the way
                           update_one() and update_many() expect, e.g.
                           {"$set": {"outcome_type": "Transfer"}}.
                           A plain dictionary with no "$" operators, such as
                           {"outcome_type": "Transfer"}, is treated as $set.
        :param many: keyword-only. True (the default) changes every matching
                     document with update_many(); False changes only the
                     first match with update_one().
        :return: the number of documents modified, or 0 if the input is
                 invalid, nothing matches, or an error occurs. A document
                 that already holds the new values matches but is not
                 modified, so it is not counted.
        """
        # Validate the query. An empty filter would match the whole
        # collection, so it is refused rather than silently updating
        # all 10,000 records.
        if not isinstance(query, dict) or not query:
            print("update() error: query must be a non-empty dictionary.")
            return 0

        # Validate the changes.
        if not isinstance(new_values, dict) or not new_values:
            print("update() error: new_values must be a non-empty dictionary.")
            return 0

        # update_one()/update_many() require update operators such as
        # $set, $inc or $unset at the top level. Count how many top-level
        # keys are operators to decide how to send the changes.
        operator_keys = [key for key in new_values
                         if isinstance(key, str) and key.startswith("$")]

        if len(operator_keys) == len(new_values):
            # Every key is an operator: send the document unchanged.
            update_document = new_values
        elif not operator_keys:
            # No operators: treat the dictionary as fields to $set.
            update_document = {"$set": new_values}
        else:
            # A mix such as {"$set": {...}, "name": "Rex"} is ambiguous.
            print("update() error: new_values cannot mix '$' operators "
                  "with plain field names.")
            return 0

        try:
            # Choose the driver call based on the many flag.
            if many:
                result = self.collection.update_many(query, update_document)
            else:
                result = self.collection.update_one(query, update_document)

            # modified_count is the number of documents actually changed.
            return result.modified_count

        except DATABASE_ERRORS as error:
            # Covers invalid operators, attempts to change _id, permission
            # problems, lost connections, and other driver errors.
            print(f"update() error: {error}")
            return 0

    def delete(self, query, *, many=True):
        """
        Find documents that match a query and remove them (the "D" in CRUD).

        :param query: dictionary of key/value pairs that selects the
                      documents to remove, e.g. {"animal_id": "A746874"}.
                      An empty dictionary is rejected so that one mistake
                      cannot empty the collection.
        :param many: keyword-only. True (the default) removes every matching
                     document with delete_many(); False removes only the
                     first match with delete_one().
        :return: the number of documents removed, or 0 if the query is
                 invalid, nothing matches, or an error occurs
        """
        # Validate the query. An empty filter would match (and delete)
        # every document, so it is refused.
        if not isinstance(query, dict) or not query:
            print("delete() error: query must be a non-empty dictionary.")
            return 0

        try:
            # Choose the driver call based on the many flag.
            if many:
                result = self.collection.delete_many(query)
            else:
                result = self.collection.delete_one(query)

            # deleted_count is the number of documents removed.
            return result.deleted_count

        except DATABASE_ERRORS as error:
            print(f"delete() error: {error}")
            return 0