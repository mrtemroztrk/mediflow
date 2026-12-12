"""Regression checks for the examples and the less obvious edge cases."""

import unittest
from random import Random

from veri_io import adim_yukle

registry = adim_yukle("1-hasta-kayitlari")
triage = adim_yukle("2-acil-triyaj")
clinical = adim_yukle("3-klinik-araclar")
timeline = adim_yukle("4-hasta-gecmisi")
lab = adim_yukle("5-laboratuvar")
outbreak = adim_yukle("6-temas-kumeleri")
campus = adim_yukle("7-kampus-ve-organizasyon")
exchange = adim_yukle("8-eczane-ve-veri")


def patient(key):
    return registry.Patient(key, "Merve", "Kaya", 2000, "A+", 0)


class RegistryTests(unittest.TestCase):
    def test_checksum_and_mask(self):
        self.assertTrue(registry.valid_id("10000000078"))
        for bad in ("10000000079", "00000000000", "١0000000078", "", "1000000x078"):
            self.assertFalse(registry.valid_id(bad))
        mask = registry.add_allergy(0, 7)
        self.assertTrue(registry.has_one_allergy(mask))
        self.assertFalse(registry.has_one_allergy(0))
        self.assertEqual(registry.allergy_names(registry.add_allergy(mask, 1)), ["latex", "peanut"])
        self.assertTrue(registry.anagrams("Merve", "Mevre"))
        self.assertFalse(registry.anagrams("aab", "abb"))

    def test_bst_insert_find_and_three_delete_cases(self):
        tree = registry.PatientBST()
        root = patient("4")
        self.assertTrue(tree.insert_iterative(root))
        for key in ("2", "6", "1", "3", "5", "8", "7"):
            self.assertTrue(tree.insert_recursive(patient(key)))
        self.assertFalse(tree.insert_iterative(patient("4")))
        self.assertFalse(tree.insert_recursive(patient("4")))
        self.assertIs(tree.search_iterative("4"), root)
        self.assertIs(tree.search_recursive("4"), root)
        self.assertEqual(tree.level_counts(), [1, 2, 4, 1])
        for key in ("1", "8", "4"):  # Leaf, one child, two children including root.
            self.assertEqual(tree.delete(key).patient_id, key)
            self.assertIsNone(tree.search_iterative(key))
            self.assertIsNone(tree.search_recursive(key))
        self.assertEqual([record.patient_id for record in tree.in_order()], list("23567"))
        self.assertIsNone(tree.delete("9"))

    def test_hash_collisions_and_repeated_rows(self):
        seen = registry.ChainedHashSet(2)
        self.assertTrue(seen.add("a"))
        self.assertTrue(seen.add("c"))
        self.assertFalse(seen.add("a"))
        ids = ["a", "b", "a", "a", "b"]
        self.assertEqual(registry.duplicate_pairs(ids), [(0, 2), (0, 3), (1, 4), (2, 3)])
        self.assertEqual(registry.duplicate_rows(ids), [2, 3, 4])

    def test_invalid_duplicates_appear_in_both_reports(self):
        valid = dict(patient("10000000078").__dict__)
        invalid = dict(valid, patient_id="10000000079")
        typo = dict(valid, first_name="Mevre")
        rows = [valid, invalid, typo, invalid]
        tree, rejected, typos = registry.build_registry(rows)
        self.assertEqual([row[0] for row in rejected], [3, 5])
        self.assertEqual(registry.duplicate_rows([row["patient_id"] for row in rows]), [2, 3])
        self.assertEqual(typos, [(4, valid["patient_id"], "Merve", "Mevre")])
        self.assertEqual(tree.search_iterative(valid["patient_id"]).first_name, "Merve")
        self.assertIsNone(tree.search_iterative(invalid["patient_id"]))


class TriageTests(unittest.TestCase):
    def test_queues_keep_fifo_across_wraparound_or_partial_transfer(self):
        for queue_type in (triage.CircularQueue, triage.TwoStackQueue):
            with self.subTest(queue=queue_type):
                waiting = queue_type(2)
                self.assertTrue(waiting.append("A"))
                self.assertTrue(waiting.append("B"))
                self.assertFalse(waiting.append("overflow"))
                self.assertEqual(waiting.popleft(), "A")
                self.assertTrue(waiting.append("C"))
                self.assertEqual([waiting.popleft(), waiting.popleft()], ["B", "C"])
                with self.assertRaises(IndexError):
                    waiting.popleft()

    def test_diversion_departure_promotion_and_priority(self):
        def arrival(level, index, outcome="stay", minute=300):
            return {"arrival_minute": minute, "triage_level": level,
                    "patient_id": str(index), "outcome": outcome}
        data = [arrival(3, index) for index in range(41)]
        data += [arrival(2, 99), arrival(3, 100, "left"), arrival(1, 101)]
        baseline = triage.simulate(data)
        self.assertEqual(baseline, triage.simulate(data, triage.TwoStackQueue))
        result = triage.simulate(data, triage.CircularDeque, advanced=True)
        self.assertEqual([event[2] for event in result["diversions"]], ["40", "100"])
        self.assertEqual([service[3] for service in result["services"][:3]], ["101", "0", "99"])
        self.assertEqual(result["promotions"], [(300, 1, "0", 3, 2)])
        waiting = [arrival(4, index) for index in range(11)] + [arrival(4, 11, "left")]
        result = triage.simulate(waiting, triage.CircularDeque, advanced=True)
        self.assertEqual(result["departures"][0][2], "11")

    def test_simulation_rejects_invalid_arrival_order_and_priority(self):
        first = {"arrival_minute": 4, "patient_id": "A", "triage_level": 1}
        too_early = dict(first, arrival_minute=3)
        invalid_level = dict(first, triage_level=0)
        for arrivals in ([first, too_early], [invalid_level], [dict(first, arrival_minute=-1)]):
            with self.assertRaises(ValueError):
                triage.simulate(arrivals)


class ClinicalAndTimelineTests(unittest.TestCase):
    def test_postfix_precedence_position_and_associativity(self):
        tokens = clinical.to_postfix("(weight - 5) * 4 / (age + 3)")
        self.assertEqual(tokens, "weight 5 - 4 * age 3 + /".split())
        self.assertAlmostEqual(clinical.evaluate_postfix(tokens, {"weight": 60, "age": 12}), 220 / 15)
        self.assertEqual(clinical.evaluate_postfix(clinical.to_postfix("8 / 2 / 2"), {}), 2)
        for expression, position in (("(1 + 2", 1), ("1 + 2)", 6), ("1 + ()", 6), ("1 2", 3)):
            with self.subTest(expression=expression):
                with self.assertRaises(clinical.FormulaError) as error:
                    clinical.to_postfix(expression)
                self.assertEqual(error.exception.position, position)
        with self.assertRaises(ZeroDivisionError):
            clinical.evaluate_postfix(clinical.to_postfix("1 / (2 - 2)"), {})

    def test_undo_eviction_and_equal_minima(self):
        tree = registry.PatientBST()
        original = patient("1")
        tree.insert_iterative(original)
        history = clinical.UndoHistory(tree)
        for index in range(1, 12):
            history.edit("1", "first_name", str(index))
        for expected in range(10, 0, -1):
            history.undo()
            self.assertEqual(original.first_name, str(expected))
        self.assertIsNone(history.undo())
        monitor = clinical.MinStack()
        for reading in (96, 85, 85, 95):
            monitor.push(reading)
        for expected_minimum in (85, 85, 96, None):
            monitor.pop()
            self.assertEqual(monitor.get_min(), expected_minimum)
        for reverse in (clinical.reverse_slice, clinical.reverse_loop, clinical.reverse_stack):
            self.assertEqual(reverse("Çağrı"), "ırğaÇ")

    def test_timeline_relinks_nodes_and_floyd_finds_middle_entry(self):
        visits = timeline.Timeline()
        first = visits.append({"result_id": "A", "timestamp_s": 2})
        last = visits.append({"result_id": "C", "timestamp_s": 13})
        middle = visits.insert_in_order({"result_id": "B", "timestamp_s": 5})
        self.assertEqual(visits.search_by_date(5), [middle.result])
        visits.reverse()
        self.assertIs(visits.head, last)
        self.assertIs(last.next, middle)
        self.assertIs(middle.previous, last)
        self.assertIs(visits.tail, first)
        visits.remove("B")
        self.assertEqual([row["result_id"] for row in visits], ["C", "A"])

        first, entry, last = (timeline.ReferralNode(letter) for letter in "ABC")
        first.next, entry.next = entry, last
        self.assertIsNone(timeline.loop_entry(first))
        last.next = entry
        self.assertIs(timeline.loop_entry(first), entry)
        last.next = last
        self.assertIs(timeline.loop_entry(last), last)


class LabTests(unittest.TestCase):
    def test_all_ten_sorts_against_reference(self):
        rng = Random(4)
        random_data = [rng.randrange(100) for _ in range(100)]
        ordered = sorted(random_data)
        nearly = ordered[:]
        nearly[45], nearly[55] = nearly[55], nearly[45]
        self.assertNotEqual(nearly, ordered)
        for sort in (
            lab.selection_sort, lab.bubble_sort, lab.insertion_sort,
            lab.merge_sort, lab.quick_sort, lab.comb_sort, lab.counting_sort,
            lab.radix_sort, lab.bucket_sort, lab.tim_sort,
        ):
            for values in ([], [1], random_data, ordered, ordered[::-1], nearly, [42] * 100):
                with self.subTest(sort=sort.__name__, size=len(values)):
                    key = (lambda value: value / 100) if sort is lab.bucket_sort else int
                    self.assertEqual(sort(values, key), sorted(values))
        self.assertEqual(lab.bucket_sort([1.0, 0.9, 0.0]), [0.0, 0.9, 1.0])

    def test_stable_sorts_keep_equal_key_order(self):
        sample = [(integer % 3, integer) for integer in range(101)]
        for sort in (
            lab.bubble_sort, lab.insertion_sort, lab.merge_sort,
            lab.counting_sort, lab.radix_sort, lab.bucket_sort, lab.tim_sort,
        ):
            def key(item):
                return item[0] / 3 if sort is lab.bucket_sort else item[0]
            self.assertEqual(sort(sample, key), sorted(sample, key=key))

    def test_searches_find_hits_and_reject_misses(self):
        for size in (0, 1, 2, 8, 21, 128):
            values = list(range(0, size * 2, 2))
            for name, search in lab.SEARCHES:
                source = lab.MonitorLog(values) if name == "Exponential" else values
                for target in range(-1, size * 2 + 2):
                    self.assertEqual(search(source, target)[0],
                                     target // 2 if target in values else -1)
        for calculate in (lab.fibonacci_recursive, lab.fibonacci_iterative,
                          lab.fibonacci_memoized):
            self.assertEqual(calculate(10), 55)
        self.assertEqual(lab.fibonacci_bound(6000), (20, 6765, 4181))
        self.assertEqual(lab.fibonacci_bound(300000), (28, 317811, 196418))

    def test_search_counts_each_actual_key_comparison(self):
        class CountedKey:
            comparisons = 0

            def __init__(self, number):
                self.number = number

            def __eq__(self, target):
                CountedKey.comparisons += 1
                return self.number == target

            def __ge__(self, target):
                CountedKey.comparisons += 1
                return self.number >= target

            def __gt__(self, target):
                CountedKey.comparisons += 1
                return self.number > target

            def __lt__(self, target):
                CountedKey.comparisons += 1
                return self.number < target

        values = [CountedKey(number) for number in range(0, 44, 2)]
        for name, search in lab.SEARCHES:
            source = lab.MonitorLog(values) if name == "Exponential" else values
            for target in (-1, 0, 21, 42, 49):
                CountedKey.comparisons = 0
                _, compared = search(source, target)
                self.assertEqual(compared, CountedKey.comparisons, (name, target))


class OutbreakAndCampusTests(unittest.TestCase):
    def test_union_find_consistency_and_replay(self):
        contacts = [(1, 2, 3), (0, 1, 2), (3, 4, 1), (2, 3, 9), (2, 1, 3)]
        for structure in outbreak.UNION_TYPES:
            uf = outbreak.connect_all(contacts, 6, structure)
            self.assertTrue(uf.connected(0, 4))
            self.assertFalse(uf.connected(5, 4))
            self.assertEqual(outbreak.exposure_summary(uf, list("ABCDEF"), [0, 4]),
                             (2, 5, list("ABCDE")))
        counts, first = outbreak.replay_month(contacts, 6, [0, 4])
        self.assertEqual(counts[:3], [3, 4, 5])
        self.assertEqual(first, 9)
        self.assertIsNone(outbreak.replay_month(contacts, 6, [0, 0])[1])

    def test_mst_triangular_index_and_binary_inversion(self):
        names = ["Data Center", "A", "B", "C"]
        edges = [("A", "B", 6), ("Data Center", "A", 2), ("Data Center", "B", 3),
                 ("B", "C", 4), ("Data Center", "C", 10)]
        matrix = campus.route_matrix(names, edges)
        for selected in (campus.kruskal(names, edges), campus.prim(names, matrix)):
            self.assertEqual(len(selected), 3)
            self.assertEqual(sum(edge[2] for edge in selected), 9)
        compact = campus.lower_triangle(matrix)
        self.assertEqual(len(compact), 10)
        for row in range(len(names)):
            for column in range(len(names)):
                self.assertEqual(compact[campus.triangle_index(row, column)], matrix[row][column])

        root, child, sibling, employee = (campus.OrgNode(key, key, "") for key in "ABCD")
        root.children.extend([child, sibling])
        child.children.append(employee)
        binary = campus.to_binary(root)
        self.assertEqual(campus.headcount(root), 3)
        self.assertEqual([node.node_id for node in campus.depth_first(binary, "pre")], list("ABDC"))
        self.assertFalse(campus.binary_types(binary)["full"])
        original = campus.binary_shape(binary)
        campus.mirror(binary)
        campus.mirror(binary)
        self.assertEqual(campus.binary_shape(binary), original)


class ExchangeTests(unittest.TestCase):
    def test_matrix_and_coincidences(self):
        matrix = [[2, 0], [1, 3]]
        self.assertEqual(exchange.transpose(matrix), [[2, 1], [0, 3]])
        self.assertEqual(exchange.daily_costs(matrix, [2, 5]), [4, 17])
        self.assertEqual(exchange.add_matrices(matrix, matrix), [[4, 0], [2, 6]])
        self.assertEqual(exchange.gcd(6, 8), 2)
        self.assertEqual(exchange.lcm(6, 8), 24)
        self.assertEqual(exchange.dose_coincidences([1, 2, 0], [6, 8, 4]),
                         ([(0, 1, [0])], [0]))
        with self.assertRaises(ValueError):
            exchange.daily_costs(matrix, [2])
        with self.assertRaises(ValueError):
            exchange.transpose([[1, 2], [3]])
        with self.assertRaises(ValueError):
            exchange.add_matrices(matrix, [[1], [2]])
        with self.assertRaises(ValueError):
            exchange.add_matrices(matrix, [[1, 2]])

    def test_lists_encodings_and_overlapping_palindromes(self):
        self.assertEqual(exchange.merge_visits([1, 3], [2, 3, 4]), [1, 2, 3, 3, 4])
        for intersection in (exchange.intersection_two_pointers, exchange.intersection_set):
            self.assertEqual(intersection([1, 2, 2, 3], [2, 2, 4]), [2])
        schedule = ["A", "0", "B", "0", "C"]
        exchange.move_zeros(schedule)
        self.assertEqual(schedule, ["A", "B", "C", "0", "0"])
        self.assertEqual(exchange.last_digit("Ward C room 281 bed 1 needs cleaning"), 1)
        cipher = exchange.caesar("Az, yZ!", 7)
        self.assertEqual(exchange.try_all_keys(cipher)[7], (7, "Az, yZ!"))
        self.assertEqual(exchange.palindrome_sites("ATATATAT"),
                         [(1, 6, "ATATAT"), (1, 8, "ATATATAT"),
                          (2, 6, "TATATA"), (3, 6, "ATATAT")])
        self.assertEqual(exchange.palindrome_sites("NATATAT"), [(2, 6, "ATATAT")])


if __name__ == "__main__":
    unittest.main()
