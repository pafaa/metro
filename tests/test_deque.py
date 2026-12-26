import unittest

from metro.data_structures import Deque


class DequeTests(unittest.TestCase):
    def test_append_and_popleft_follow_fifo_order(self):
        deque = Deque()
        deque.append("A")
        deque.append("B")
        deque.append("C")

        self.assertEqual(deque.popleft(), "A")
        self.assertEqual(deque.popleft(), "B")
        self.assertEqual(deque.popleft(), "C")
        self.assertTrue(deque.is_empty())

    def test_appendleft_and_pop_follow_stack_order(self):
        deque = Deque()
        deque.appendleft("A")
        deque.appendleft("B")
        deque.appendleft("C")

        self.assertEqual(deque.pop(), "A")
        self.assertEqual(deque.pop(), "B")
        self.assertEqual(deque.pop(), "C")
        self.assertTrue(deque.is_empty())

    def test_operations_at_both_ends_can_be_mixed(self):
        deque = Deque()
        deque.append("B")
        deque.appendleft("A")
        deque.append("C")
        deque.appendleft("Start")

        self.assertEqual(list(deque), ["Start", "A", "B", "C"])
        self.assertEqual(deque.popleft(), "Start")
        self.assertEqual(deque.pop(), "C")
        self.assertEqual(deque.popleft(), "A")
        self.assertEqual(deque.pop(), "B")
        self.assertTrue(deque.is_empty())

    def test_peek_does_not_remove_values(self):
        deque = Deque()
        deque.append("front")
        deque.append("rear")

        self.assertEqual(deque.peek(), "front")
        self.assertEqual(deque.peek_rear(), "rear")
        self.assertEqual(len(deque), 2)

    def test_size_changes_after_insertions_and_removals(self):
        deque = Deque()
        self.assertEqual(len(deque), 0)

        deque.append(1)
        deque.appendleft(2)
        self.assertEqual(len(deque), 2)

        deque.pop()
        self.assertEqual(len(deque), 1)

        deque.popleft()
        self.assertEqual(len(deque), 0)

    def test_removing_last_item_resets_both_ends(self):
        deque = Deque()
        deque.append("only")

        self.assertEqual(deque.pop(), "only")
        self.assertIsNone(deque.front)
        self.assertIsNone(deque.rear)

        deque.appendleft("again")
        self.assertEqual(deque.popleft(), "again")
        self.assertIsNone(deque.front)
        self.assertIsNone(deque.rear)

    def test_removing_from_empty_deque_raises(self):
        deque = Deque()

        with self.assertRaises(IndexError):
            deque.pop()

        with self.assertRaises(IndexError):
            deque.popleft()

    def test_peeking_into_empty_deque_raises(self):
        deque = Deque()

        with self.assertRaises(IndexError):
            deque.peek()

        with self.assertRaises(IndexError):
            deque.peek_rear()


if __name__ == "__main__":
    unittest.main()
