"""
Created on 6 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/telemetry/test_odometer.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.telemetry.odometer import Odometer
from mrcs_core.data.iso_datetime import ISODatetime
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestOdometer(MRCSTestCase):

    def test_construct(self):
        now = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, now)
        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, speed:0.0, '
                         'distance:0.0, rec_time:ISODatetime:{2026-12-06T08:43:20.778+00:00}}', str(obj1))


    def test_start(self):
        obj1 = Odometer.start('MPU1', 'BLK1', 'BLK2')
        self.assertEqual('MPU1', obj1.mpu_label)
        self.assertEqual('BLK1', obj1.current_block_label)
        self.assertEqual('BLK2', obj1.next_block_label)
        self.assertEqual(0.0, obj1.speed)
        self.assertEqual(0.0, obj1.distance)


    def test_update_speed_1(self):
        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = ISODatetime.construct_from_jdict('2026-12-06T08:43:30.778+00:00')
        obj1.update_speed(10.0, test_now=now)

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, speed:2.778, '
                         'distance:13.89, rec_time:ISODatetime:{2026-12-06T08:43:30.778+00:00}}', str(obj1))


    def test_update_speed_2(self):
        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = ISODatetime.construct_from_jdict('2026-12-06T08:43:30.778+00:00')
        obj1.update_speed(10.0, test_now=now)

        now = ISODatetime.construct_from_jdict('2026-12-06T08:43:40.778+00:00')
        obj1.update_speed(20.0, test_now=now)

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, speed:5.556, '
                         'distance:55.56, rec_time:ISODatetime:{2026-12-06T08:43:40.778+00:00}}', str(obj1))


    def test_update_speed_ms(self):
        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = ISODatetime.construct_from_jdict('2026-12-06T08:43:30.889+00:00')
        obj1.update_speed(10.0, test_now=now)

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK1, next_block_label:BLK2, speed:2.778, '
                         'distance:14.044, rec_time:ISODatetime:{2026-12-06T08:43:30.889+00:00}}', str(obj1))


    def test_eq(self):
        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj2 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        self.assertTrue(obj1 == obj2)


    def test_neq(self):
        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj2 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        now = ISODatetime.construct_from_jdict('2026-12-06T08:43:30.889+00:00')
        obj2.update_speed(10.0, test_now=now)

        self.assertFalse(obj1 == obj2)


    def test_shift_blocks(self):
        start = ISODatetime.construct_from_jdict('2026-12-06T08:43:20.778+00:00')
        obj1 = Odometer('MPU1', 'BLK1', 'BLK2', 0.0, 0.0, start)

        obj1.shift_blocks('BLK3')

        self.assertEqual('Odometer:{mpu_label:MPU1, current_block_label:BLK2, next_block_label:BLK3, speed:0.0, '
                         'distance:0.0, rec_time:ISODatetime:{2026-12-06T08:43:20.778+00:00}}', str(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
