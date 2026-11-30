"""Checks for result.py. Run: python tests/python/test_result.py (no Home Assistant needed)."""

import importlib.util
import pathlib
import unittest

_path = pathlib.Path(__file__).parents[2] / "custom_components" / "storagesystem" / "result.py"
_spec = importlib.util.spec_from_file_location("result", _path)
result = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(result)


def box(box_id, location_id):
    return {"boxId": box_id, "label": box_id, "locationId": location_id}


class LocationIds(unittest.TestCase):
    def test_answer_lists_every_place_once_best_first(self):
        payload = {"decision": "answer", "matches": [box("A", "S-1"), box("B", "S-2"), box("C", "S-1"), box("D", "")]}
        built = result.build_result(payload, mode="ask", query="q")
        self.assertEqual(built["location_id"], "S-1")
        self.assertEqual(built["location_ids"], ["S-1", "S-2"])

    def test_clarify_and_plain_search_keep_only_the_best_place(self):
        for payload in ({"decision": "clarify", "matches": [box("A", "S-1"), box("B", "S-2")]},
                        {"matches": [box("A", "S-1"), box("B", "S-2")]}):
            self.assertEqual(result.build_result(payload, mode="search", query="q")["location_ids"], ["S-1"])

    def test_no_match_and_error_give_an_empty_list(self):
        self.assertEqual(result.build_result({"decision": "answer", "matches": []}, mode="ask", query="q")["location_ids"], [])
        self.assertEqual(result.build_result({}, mode="ask", query="q")["location_ids"], [])
        self.assertEqual(result.build_error_result(mode="ask", query="q", message="x")["location_ids"], [])


if __name__ == "__main__":
    unittest.main()
