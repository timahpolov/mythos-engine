import unittest
from world_state import CanonError, apply_scene, load_world


class TestWorldState(unittest.TestCase):
    def test_valid_scene_advances_world(self):
        state = load_world("worlds/citadel_demo.json")
        next_state = apply_scene(
            state,
            [
                {"type": "move", "actor": "aldric", "to": "port"},
                {
                    "type": "transfer_item",
                    "item": "seal",
                    "from_actor": "aldric",
                    "to_actor": "mira",
                },
            ],
        )
        self.assertEqual(next_state["step"], 2)
        self.assertEqual(next_state["characters"]["aldric"]["location"], "port")
        self.assertEqual(next_state["items"]["seal"]["owner"], "mira")
        self.assertEqual(state["step"], 0)

    def test_transfer_fails_in_different_locations(self):
        state = load_world("worlds/citadel_demo.json")
        with self.assertRaises(CanonError):
            apply_scene(
                state,
                [
                    {
                        "type": "transfer_item",
                        "item": "seal",
                        "from_actor": "aldric",
                        "to_actor": "mira",
                    }
                ],
            )

    def test_failed_scene_rolls_back_completely(self):
        state = load_world("worlds/citadel_demo.json")
        with self.assertRaises(CanonError):
            apply_scene(
                state,
                [
                    {"type": "move", "actor": "aldric", "to": "port"},
                    {"type": "kill", "actor": "aldric", "target": "mira"},
                    {"type": "move", "actor": "mira", "to": "crypt"},
                ],
            )
        self.assertEqual(state["step"], 0)
        self.assertEqual(state["characters"]["aldric"]["location"], "citadel")
        self.assertEqual(state["characters"]["mira"]["status"], "alive")

    def test_unknown_character_raises_canon_error(self):
        state = load_world("worlds/citadel_demo.json")
        with self.assertRaises(CanonError):
            apply_scene(state, [{"type": "move", "actor": "ghost", "to": "port"}])

    def test_self_transfer_raises_canon_error(self):
        state = load_world("worlds/citadel_demo.json")
        with self.assertRaises(CanonError):
            apply_scene(
                state,
                [
                    {
                        "type": "transfer_item",
                        "item": "seal",
                        "from_actor": "aldric",
                        "to_actor": "aldric",
                    }
                ],
            )

    def test_unowned_item_cannot_be_transferred(self):
        state = load_world("worlds/citadel_demo.json")
        state["items"]["seal"] = {"owner": None, "location": "citadel"}
        with self.assertRaises(CanonError):
            apply_scene(
                state,
                [
                    {
                        "type": "transfer_item",
                        "item": "seal",
                        "from_actor": "aldric",
                        "to_actor": "mira",
                    }
                ],
            )


if __name__ == "__main__":
    unittest.main()           