import copy
import unittest
from unittest.mock import patch

from backend import database


class FakeCollection:
    def __init__(self, documents=()):
        self.documents = {doc["_id"]: copy.deepcopy(doc) for doc in documents}

    def count_documents(self, query):
        return len(self.documents)

    def insert_one(self, document):
        if document["_id"] in self.documents:
            raise AssertionError("Duplicate activity")
        self.documents[document["_id"]] = copy.deepcopy(document)

    def update_one(self, query, update, upsert=False):
        if upsert and query["_id"] not in self.documents:
            self.insert_one({"_id": query["_id"], **update["$setOnInsert"]})


class InitDatabaseTests(unittest.TestCase):
    def test_existing_database_gets_manga_without_losing_other_activities(self):
        activities = FakeCollection([{"_id": "Chess Club", "participants": ["student"]}])
        teachers = FakeCollection([{"_id": "teacher"}])

        with patch.object(database, "activities_collection", activities), patch.object(
            database, "teachers_collection", teachers
        ):
            database.init_database()
            database.init_database()

        self.assertEqual(activities.documents["Chess Club"]["participants"], ["student"])
        self.assertEqual(
            activities.documents["Manga Maniacs"]["max_participants"], 15
        )
        self.assertEqual(len(activities.documents), 2)

    def test_existing_manga_registrations_are_preserved(self):
        activities = FakeCollection([{"_id": "Manga Maniacs", "participants": ["student"]}])
        teachers = FakeCollection([{"_id": "teacher"}])

        with patch.object(database, "activities_collection", activities), patch.object(
            database, "teachers_collection", teachers
        ):
            database.init_database()

        self.assertEqual(activities.documents["Manga Maniacs"]["participants"], ["student"])

    def test_empty_database_is_seeded_without_duplicate_manga(self):
        activities = FakeCollection()
        teachers = FakeCollection()

        with patch.object(database, "activities_collection", activities), patch.object(
            database, "teachers_collection", teachers
        ):
            database.init_database()

        self.assertEqual(len(activities.documents), len(database.initial_activities))
        self.assertIn("Manga Maniacs", activities.documents)


if __name__ == "__main__":
    unittest.main()
