import unittest
from unittest.mock import patch

from serial import SerialException

from maze_chase.controller import Controller, Input, InputDecoder


class DecoderTests(unittest.TestCase):
    def test_partial_frames_and_cumulative_presses(self):
        decoder = InputDecoder()
        self.assertEqual(decoder.feed(b"noise\nR,1\nI,1,U,"), (Input(), False))
        self.assertEqual(decoder.feed(b"10,20\r\nI,1,R,12,21\n"), (Input("R", 2, 1), True))
        self.assertEqual(decoder.feed(b"I,1,R,12,21\n"), (Input("R"), True))

    def test_overlong_and_malformed_input_recovers(self):
        decoder = InputDecoder()
        data = b"x" * 65 + b"I,1,U,1,0\nI,2,D,0,0\nI,1,X,0,0\nI,1,U,4294967296,0\n"
        self.assertEqual(decoder.feed(data), (Input(), False))
        self.assertEqual(decoder.feed(b"I,1,D,1,0\n"), (Input("D"), True))

    def test_counter_wrap_and_reboot_baseline(self):
        decoder = InputDecoder()
        decoder.feed(b"I,1,N,4294967295,9\n")
        self.assertEqual(decoder.feed(b"I,1,L,0,10\n"), (Input("L", 1, 1), True))
        self.assertEqual(decoder.feed(b"R,1\nI,1,N,0,0\n"), (Input(), True))

    def test_missed_reboot_notice_does_not_create_phantom_presses(self):
        decoder = InputDecoder()
        decoder.feed(b"I,1,N,50,4\n")
        self.assertEqual(decoder.feed(b"I,1,N,0,0\n"), (Input(), True))
        self.assertEqual(decoder.feed(b"I,1,N,1,0\n"), (Input(starts=1), True))


class FakeSerial:
    def __init__(self, data=b""):
        self.data = data
        self.writes = []
        self.closed = False

    @property
    def in_waiting(self):
        return len(self.data)

    def read(self, count):
        data, self.data = self.data[:count], self.data[count:]
        return data

    def write(self, data):
        self.writes.append(data)
        return len(data)

    def close(self):
        self.closed = True


class ControllerTests(unittest.TestCase):
    @patch("maze_chase.controller.Serial")
    def test_state_heartbeat_event_and_reconnect(self, serial_factory):
        first = FakeSerial(b"I,1,D,1,2\n")
        second = FakeSerial(b"R,1\nI,1,U,0,0\n")
        serial_factory.side_effect = [first, second]
        controller = Controller("COM5")
        self.assertEqual(controller.poll(10.0), Input("D"))
        controller.feedback(10.0, 2, True, "PELLET")
        controller.feedback(10.1, 2, True, None)
        controller.feedback(10.3, 2, True, None)
        self.assertEqual(first.writes, [b"S,1,2,1\n", b"B,1,25\n", b"S,1,2,1\n"])
        self.assertEqual(controller.poll(10.7), Input())
        self.assertTrue(first.closed)
        self.assertFalse(controller.connected)
        self.assertEqual(controller.poll(11.0), Input())
        self.assertEqual(controller.poll(11.8), Input("U"))
        controller.feedback(11.8, 2, True, None)
        self.assertEqual(second.writes, [b"S,1,2,1\n"])
        controller.close()

    @patch("maze_chase.controller.Serial", side_effect=SerialException)
    def test_unavailable_port_preserves_keyboard_fallback(self, serial_factory):
        controller = Controller("COM5")
        self.assertEqual(controller.poll(1.0), Input())
        self.assertEqual(controller.poll(1.1), Input())
        self.assertFalse(controller.connected)
        self.assertEqual(serial_factory.call_count, 1)
