import unittest

from pet_app.domain.behavior import Behavior, State
from pet_app.domain.hamster_actions import ACTIONS, ActionController, Priority


class HamsterActionsTests(unittest.TestCase):
    def controller(self):
        return ActionController({"wheel_run": 6., "tiny_kiss": .5})

    def test_catalog_has_six_actions_and_one_pass_policy(self):
        self.assertEqual(len(ACTIONS), 6)
        self.assertFalse(ACTIONS["tiny_kiss"].loop)
        self.assertIsNone(ACTIONS["tiny_kiss"].seconds)
        with self.assertRaises(TypeError):
            ACTIONS["unknown"] = ACTIONS["tiny_kiss"]

    def test_completion_returns_idle_without_automatic_selection(self):
        c = self.controller()
        self.assertTrue(c.request("wheel_run"))
        c.advance(5.99)
        self.assertEqual(c.state, "wheel_run")
        c.advance(.02)
        self.assertEqual(c.state, "idle")
        c.advance(1000)
        self.assertEqual(c.state, "idle")
        self.assertTrue(c.request("tiny_kiss"))
        c.advance(.5)
        self.assertEqual(c.state, "idle")

    def test_missing_action_does_not_claim_idle_success_or_interrupt(self):
        c = self.controller()
        self.assertFalse(ActionController().request("wheel_run"))
        c.request("wheel_run")
        c.advance(1)
        self.assertFalse(c.request("drink_break"))
        self.assertEqual((c.state, c.elapsed), ("wheel_run", 1))

    def test_same_request_keeps_elapsed_and_priority_prevents_preemption(self):
        c = self.controller()
        c.request("wheel_run", Priority.AUTOMATIC)
        c.advance(1)
        self.assertTrue(c.request("wheel_run", Priority.KEYBOARD))
        self.assertEqual(c.elapsed, 1)
        self.assertFalse(c.request("tiny_kiss", Priority.AUTOMATIC))
        self.assertTrue(c.request("tiny_kiss", Priority.MANUAL))
        self.assertEqual(c.elapsed, 0)
        c.advance(.2)
        self.assertTrue(c.request("tiny_kiss"))
        self.assertEqual(c.elapsed, .2)

    def test_independent_suspensions_discard_delta_and_block_requests(self):
        c = self.controller()
        c.request("wheel_run")
        c.advance(1)
        for reason in ("pause", "hidden", "lock", "sleep"):
            c.suspend(reason)
        for reason in ("pause", "hidden", "lock"):
            c.suspend(reason, False)
            c.advance(3600)
            self.assertEqual(c.elapsed, 1)
            self.assertFalse(c.request("tiny_kiss"))
        c.suspend("sleep", False)
        c.advance(.5)
        self.assertEqual(c.elapsed, 1.5)

    def test_drag_cancels_and_release_does_not_resume_old_action(self):
        c = self.controller()
        c.request("wheel_run")
        c.set_dragging(True)
        self.assertEqual(c.state, "drag")
        self.assertFalse(c.request("tiny_kiss"))
        c.advance(99)
        c.set_dragging(False)
        self.assertEqual(c.state, "idle")
        c.request("tiny_kiss")
        c.set_dragging(False)
        self.assertEqual(c.state, "tiny_kiss")
        c.cancel()  # Pet changed or app exiting.
        self.assertEqual(c.state, "idle")

    def test_invalid_time_or_configuration_is_rejected(self):
        c = self.controller()
        for value in (-1, float("inf"), float("nan"), True, "1"):
            with self.assertRaises(ValueError):
                c.advance(value)
            with self.assertRaises(ValueError):
                ActionController({"wheel_run": value})
        with self.assertRaises(ValueError):
            ActionController({"unknown": 1})
        with self.assertRaises(ValueError):
            c.suspend("unknown")

    def test_legacy_behavior_remains_independent(self):
        legacy = Behavior()
        legacy.automatic = False
        legacy.set_state(State.WALK)
        legacy.tick(99)
        self.assertEqual(legacy.state, State.WALK)
        self.assertFalse(ActionController().request("wheel_run"))
