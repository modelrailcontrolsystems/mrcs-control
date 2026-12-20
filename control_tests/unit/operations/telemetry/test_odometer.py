"""
Created on 6 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/telemetry/test_odometer.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.telemetry.odometer import Odometer
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestOdometer(MRCSTestCase):

    def test_construct(self):
        now = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, now)
        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, '
                         'model_ms_speed:0.0, distance:0.0, rec_time:1797684160.778}', str(obj1))


    def test_start(self):
        obj1 = Odometer.start('MPU1', 'BLK1', 'BLK2')
        self.assertEqual('MPU1', obj1.mpu_label)
        self.assertEqual('BLK1', obj1.current_block_label)
        self.assertEqual('BLK2', obj1.next_block_label)
        self.assertEqual(0.0, obj1.model_ms_speed)
        self.assertEqual(0.0, obj1.distance)


    def test_update_speed_1(self):
        start = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = 1797684170.778
        obj1.update_speed(0.1, test_now=now)

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, '
                         'model_ms_speed:0.1, distance:0.5, rec_time:1797684170.778}', str(obj1))


    def test_update_speed_2(self):
        start = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = 1797684170.778
        obj1.update_speed(0.1, test_now=now)

        now = 1797684180.778
        obj1.update_speed(0.2, test_now=now)

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, '
                         'model_ms_speed:0.2, distance:2.0, rec_time:1797684180.778}', str(obj1))


    def test_update_speed_ms(self):
        start = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = 1797684170.889
        obj1.update_speed(0.1, test_now=now)

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, '
                         'model_ms_speed:0.1, distance:0.506, rec_time:1797684170.889}', str(obj1))


    def test_eq(self):
        start = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        start = 1797684160.778
        obj2 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        self.assertTrue(obj1 == obj2)


    def test_neq(self):
        start = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        start = 1797684160.778
        obj2 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = 1797684170.889
        obj2.update_speed(0.1, test_now=now)

        self.assertFalse(obj1 == obj2)


    def test_shift_blocks(self):
        start = 1797684160.778
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        obj1.shift_blocks('BLK3')

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK2, next_block_label:BLK3, '
                         'model_ms_speed:0.0, distance:0.0, rec_time:1797684160.778}', str(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
