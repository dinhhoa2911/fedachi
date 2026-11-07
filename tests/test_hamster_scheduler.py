import unittest

from pet_app.domain.hamster_scheduler import AUTOMATIC_ACTIONS, HamsterScheduler


class FixedRng:
    def choice(self, population):
        return population[0]

    def uniform(self, low, high):
        return low

    def choices(self, population, weights, k):
        self.population, self.weights = population, weights
        return [population[0]]


class HamsterSchedulerTests(unittest.TestCase):
    def test_weights_availability_and_no_consecutive_action(self):
        rng = FixedRng()
        scheduler = HamsterScheduler(rng)
        self.assertIsNone(scheduler.choose(AUTOMATIC_ACTIONS))
        scheduler.advance(8)
        self.assertEqual(scheduler.choose(AUTOMATIC_ACTIONS), "wheel_run")
        self.assertEqual(rng.weights, [3, 2, 1, 2, 2])
        scheduler.started("wheel_run")
        scheduler.advance(100)
        self.assertEqual(scheduler.choose(AUTOMATIC_ACTIONS), "drink_break")
        self.assertNotIn("wheel_run", rng.population)
        self.assertIsNone(scheduler.choose({"tiny_kiss", "missing"}))

    def test_drink_can_repeat_after_cooldown_for_single_action_pack(self):
        scheduler = HamsterScheduler(FixedRng())
        scheduler.advance(8)
        self.assertEqual(scheduler.choose({"drink_break"}), "drink_break")
        scheduler.started("drink_break")
        scheduler.advance(3)  # Three passes complete.
        scheduler.defer()
        scheduler.advance(8)
        self.assertIsNone(scheduler.choose({"drink_break"}))
        scheduler.advance(34)
        self.assertEqual(scheduler.choose({"drink_break"}), "drink_break")

    def test_manual_actions_use_cooldown_but_are_not_gated_by_scheduler(self):
        from pet_app.domain.hamster_actions import ActionController
        scheduler = HamsterScheduler(FixedRng())
        controller = ActionController({"drink_break": 3})
        for _ in range(2):
            self.assertTrue(controller.request("drink_break"))
            scheduler.started("drink_break")
            controller.advance(3)
            scheduler.advance(3)
            scheduler.defer()
        self.assertEqual(controller.state, "idle")
        self.assertIsNone(scheduler.choose(controller.available))

    def test_idle_delay_after_manual_input_or_resume_and_invalid_delta(self):
        scheduler = HamsterScheduler(FixedRng())
        scheduler.advance(100)
        scheduler.defer()
        scheduler.advance(7.99)
        self.assertIsNone(scheduler.choose(AUTOMATIC_ACTIONS))
        scheduler.advance(.02)
        self.assertIsNotNone(scheduler.choose(AUTOMATIC_ACTIONS))
        for value in (-1, True, float("inf"), float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                scheduler.advance(value)

    def test_break_uses_basic_states_without_shortening_hamster_delay(self):
        scheduler = HamsterScheduler(FixedRng())
        scheduler.started("wheel_run")
        scheduler.advance(6)
        self.assertEqual(scheduler.begin_break(), "idle")
        self.assertIsNone(scheduler.choose_basic())
        scheduler.advance(4)
        self.assertEqual(scheduler.choose_basic(), "walk")
        self.assertIsNone(scheduler.choose(AUTOMATIC_ACTIONS))
        scheduler.advance(4)
        self.assertEqual(scheduler.choose(AUTOMATIC_ACTIONS), "drink_break")
        self.assertIsNone(scheduler.choose({"wheel_run"}))
        self.assertIsNone(scheduler.choose({"tiny_kiss"}))

    def test_break_can_choose_all_three_states_and_manual_hold_defers_them(self):
        class CycleRng(FixedRng):
            def choice(self, population):
                if not hasattr(self, "sequence"):
                    self.sequence = iter(("idle", "walk", "sleep", "idle"))
                state = next(self.sequence)
                assert state in population
                return state
        scheduler = HamsterScheduler(CycleRng())
        states = [scheduler.begin_break()]
        for _ in range(3):
            scheduler.advance(4)
            states.append(scheduler.choose_basic())
        self.assertEqual(set(states), {"idle", "walk", "sleep"})
        scheduler.defer()
        scheduler.advance(7.9)
        self.assertIsNone(scheduler.choose_basic())
