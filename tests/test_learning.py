import unittest

from maze_chase.learning import (
    SEED,
    evaluate,
    scenario,
    shortest_path_reference,
    train,
)


class LearningTests(unittest.TestCase):
    def test_reset_splits_are_disjoint_and_cover_playable_starts(self):
        graph, target, training, validation, test = scenario()
        groups = [set(training), set(validation), set(test)]
        self.assertEqual(sum(map(len, groups)), len(set.union(*groups)))
        self.assertEqual(set.union(*groups), graph.keys() - {target})

    def test_learned_policy_improves_over_random_on_test_starts(self):
        graph, target, training, _, test = scenario()
        policy = train(graph, training, target, rate=0.10, exploration=0.25)
        frozen_copy = {cell: values.copy() for cell, values in policy.items()}
        baseline = evaluate(graph, test, target, None, SEED + 2)
        learned = evaluate(graph, test, target, policy, SEED + 2)
        reference = shortest_path_reference(test, target)
        self.assertGreater(learned.captures, baseline.captures)
        self.assertLess(learned.mean_steps, baseline.mean_steps)
        self.assertEqual(learned, reference)
        self.assertEqual(policy, frozen_copy)
