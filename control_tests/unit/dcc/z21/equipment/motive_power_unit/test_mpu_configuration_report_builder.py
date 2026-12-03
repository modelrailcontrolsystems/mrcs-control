"""
Created on 6 Jun 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/dcc/z21/entities/motive_power_unit/test_z21_mpu_configuration_report.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.dcc.z21.command.dataset import Dataset
from mrcs_control.dcc.z21.equipment.motive_power_unit.mpu_configuration_report_builder import \
    MPUConfigurationReportBuilder
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestMPUConfigurationReportBuilder(MRCSTestCase):

    def test_construct(self):
        chars = bytes([0x0f, 0x00, 0x40, 0x00, 0xef, 0x00, 0x04, 0x0c, 0xb5, 0x01, 0x00, 0x00, 0x00, 0x00, 0x53])
        obj1 = Dataset.construct_from_bytes(chars)
        obj2 = MPUConfigurationReportBuilder.construct_from_dataset(obj1)
        self.assertEqual('MPUConfigurationReport:{mpu_address:4, functions:-+------------------------------, '
                         'is_busy:True, stepping:STEPS_128{4}, throttle:53, reverse:False, '
                         'double_traction:False, smart_search:False}', str(obj2))


    def test_is_emergency_stop(self):
        chars = bytes([0x0f, 0x00, 0x40, 0x00, 0xef, 0x00, 0x04, 0x0c, 0xb5, 0x01, 0x00, 0x00, 0x00, 0x00, 0x53])
        obj1 = Dataset.construct_from_bytes(chars)
        obj2 = MPUConfigurationReportBuilder.construct_from_dataset(obj1)
        self.assertEqual(False, obj2.is_emergency_stop)


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
