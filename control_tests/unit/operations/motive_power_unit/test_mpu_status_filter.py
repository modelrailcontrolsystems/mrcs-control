"""
Created on 28 Nov 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/motive_power_unit/test_mpu_status_filter.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.motive_power_unit.mpu_status_filter import MPUStatusFilter
from mrcs_core.equipment.motive_power_unit.mpu_enums import MPUDirection
from mrcs_core.equipment.motive_power_unit.mpu_functions import MPUFunctions
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus


# --------------------------------------------------------------------------------------------------------------------

class TestMPUStatusFilter(unittest.TestCase):

    @classmethod
    def __sample_status_mpu_1_1(cls):
        return MPUStatus('A', 1, MPUFunctions([True]), 0, 0, 0.0,
                         MPUDirection.FORWARD)


    @classmethod
    def __sample_status_mpu_1_2(cls):
        return MPUStatus('A', 1, MPUFunctions([True]), 0, 10, 5.5,
                         MPUDirection.FORWARD)


    @classmethod
    def __sample_status_mpu_2_1(cls):
        return MPUStatus('B', 2, MPUFunctions([True]), 0, 0, 0.0,
                         MPUDirection.FORWARD)


    @classmethod
    def __sample_status_mpu_2_2(cls):
        return MPUStatus('B', 2, MPUFunctions([True]), 0, 10, 5.5,
                         MPUDirection.FORWARD)


    # ----------------------------------------------------------------------------------------------------------------

    def test_empty(self):
        obj1 = MPUStatusFilter()
        result = obj1.has_changed(self.__sample_status_mpu_1_1())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'speed_setting:0, reported_speed:0, actual_speed:0.0, direction:FORWARD{0}}}}', str(obj1))


    def test_empty_no_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        result = obj1.has_changed(self.__sample_status_mpu_1_1())
        self.assertFalse(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'speed_setting:0, reported_speed:0, actual_speed:0.0, direction:FORWARD{0}}}}', str(obj1))


    def test_empty_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        result = obj1.has_changed(self.__sample_status_mpu_1_2())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'speed_setting:0, reported_speed:10, actual_speed:5.5, direction:FORWARD{0}}}}', str(obj1))


    def test_different_empty(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        result = obj1.has_changed(self.__sample_status_mpu_2_1())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'speed_setting:0, reported_speed:0, actual_speed:0.0, direction:FORWARD{0}}, B: '
                         'MPUStatus:{label:B, mpu_address:2, functions:+, speed_setting:0, reported_speed:0, '
                         'actual_speed:0.0, direction:FORWARD{0}}}}', str(obj1))


    def test_different_no_change(self):
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        obj1.has_changed(self.__sample_status_mpu_2_1())
        result = obj1.has_changed(self.__sample_status_mpu_2_1())
        self.assertFalse(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'speed_setting:0, reported_speed:0, actual_speed:0.0, direction:FORWARD{0}}, B: '
                         'MPUStatus:{label:B, mpu_address:2, functions:+, speed_setting:0, reported_speed:0, '
                         'actual_speed:0.0, direction:FORWARD{0}}}}', str(obj1))


    def test_different_change(self):
        self.maxDiff = None
        obj1 = MPUStatusFilter()
        obj1.has_changed(self.__sample_status_mpu_1_1())
        obj1.has_changed(self.__sample_status_mpu_2_1())
        result = obj1.has_changed(self.__sample_status_mpu_2_2())
        self.assertTrue(result)
        self.assertEqual('MPUStatusFilter:{statuses:{A: MPUStatus:{label:A, mpu_address:1, functions:+, '
                         'speed_setting:0, reported_speed:0, actual_speed:0.0, direction:FORWARD{0}}, B: '
                         'MPUStatus:{label:B, mpu_address:2, functions:+, speed_setting:0, reported_speed:10, '
                         'actual_speed:5.5, direction:FORWARD{0}}}}', str(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
