"""Contract detection tests using synthetic API definitions."""

import unittest

from check_reference import endpoints, inventory, parse


def sample(field_type, description):
    return {
        "paths": {
            "/api/questions/{id}/": {
                "get": {"responses": {"200": {"$ref": "#/components/responses/question"}}}
            }
        },
        "components": {"responses": {
            "question": {
                "description": description,
                "content": {"application/json": {"schema": {
                    "properties": {"description": {"type": field_type}}
                }}}
            }
        }}
    }


class ReferenceTests(unittest.TestCase):
    def test_nested_field_named_description(self):
        def signatures(kind, prose):
            return inventory([("test", sample(kind, prose))])

        self.assertEqual(signatures("string", "old"), signatures("string", "new"))
        self.assertNotEqual(signatures("integer", "old"), signatures("string", "old"))

    def test_normalized_paths(self):
        self.assertEqual([name for name, _ in endpoints(sample("string", ""))], ["GET /questions/{}"])

    def test_duplicates_fail(self):
        with self.assertRaises(ValueError):
            inventory([("test", sample("string", ""))] * 2)

    def test_missing_definition_fails(self):
        with self.assertRaises(ValueError):
            parse("OpenAPI definition without data")


if __name__ == "__main__":
    unittest.main()
