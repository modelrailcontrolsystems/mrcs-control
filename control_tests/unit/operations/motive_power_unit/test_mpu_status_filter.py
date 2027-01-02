"""
Created on 28 Nov 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/motive_power_unit/test_mpu_status_filter.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.motive_power_unit.mpu_status_filter import MPUStatusFilter
from mrcs_core.equipment.motive_power_unit.mpu_functions import MPUFunctions
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.navigation.navigation import Direction
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMPUStatusFilter(MRCSTestCase):

    @classmethod
    def __sample_status_mpu_1_1(cls):
        return MPUStatus('A', 1, MPUFunctions([True]), 0, 0, 0.0,
                         Direction.FORWARD, 1234.5678)


    @classmethod
    def __sample_status_mpu_1_2(cls):
        return MPUStatus('A', 1, MPUFunctions([True]), 0, 10, 5.5,
                         Direction.FORWARD, 1234.5678)


    @classmethod
    def __sample_status_mpu_2_1(cls):
        return MPUStatus('B', 2, MPUFunctions([True]), 0, 0, 0.0,
                         Direction.FORWARD, 1234.5678)


    @classmethod
    def __sample_status_mpu_2_2(cls):
        return MPUStatus('B', 2, MPUFunctions([True]), 0, 10, 5.5,
                         Direction.FORWARD, 1234.5678)


    # ----------------------------------------------------------------------------------------------------------------

    def test_empty(self):
        obj1 = MPUStatusFilter()
        result = obj1.has_changed(self.__sample_status_mpu_1_1())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'throttle:0, reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, '
                         'rec_time:1234.568}}}', str(obj1))


    def test_empty_no_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        result = obj1.has_changed(self.__sample_status_mpu_1_1())
        self.assertFalse(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'throttle:0, reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, '
                         'rec_time:1234.568}}}', str(obj1))


    def test_empty_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        result = obj1.has_changed(self.__sample_status_mpu_1_2())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'throttle:0, reported_speed:10, world_kph_speed:5.5, direction:FORWARD{0}, '
                         'rec_time:1234.568}}}', str(obj1))


    def test_different_empty(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        result = obj1.has_changed(self.__sample_status_mpu_2_1())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'throttle:0, reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, '
                         'rec_time:1234.568}, B: MPUStatus:{label:B, mpu_address:2, functions:+, '
                         'throttle:0, reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, '
                         'rec_time:1234.568}}}', str(obj1))


    def test_different_no_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        obj1.has_changed(self.__sample_status_mpu_2_1())
        result = obj1.has_changed(self.__sample_status_mpu_2_1())
        self.assertFalse(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'throttle:0, reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, '
                         'rec_time:1234.568}, B: MPUStatus:{label:B, mpu_address:2, functions:+, throttle:0, '
                         'reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, rec_time:1234.568}}}',
                         str(obj1))


    def test_different_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        obj1.has_changed(self.__sample_status_mpu_2_1())
        result = obj1.has_changed(self.__sample_status_mpu_2_2())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'throttle:0, reported_speed:0, world_kph_speed:0.0, direction:FORWARD{0}, '
                         'rec_time:1234.568}, B: MPUStatus:{label:B, mpu_address:2, functions:+, throttle:0, '
                         'reported_speed:10, world_kph_speed:5.5, direction:FORWARD{0}, rec_time:1234.568}}}',
                         str(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
