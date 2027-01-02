"""
Created on 1 Jan 2027

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/telemetry/test_correction.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import json
import unittest
from collections import OrderedDict

from mrcs_control.operations.telemetry.correction import Correction
from mrcs_control.operations.telemetry.odometer import Odometer
from mrcs_core.data.json import JSONify
from mrcs_core.data.scale import Scale
from mrcs_core.equipment.block.block_occupant import BlockOccupant
from mrcs_core.equipment.motive_power_unit.mpu_telemetry import MPUTelemetry
from mrcs_core.inventory.motive_power_unit.mpu import MPU
from mrcs_core.navigation.navigation import Direction, Heading, Orientation
from mrcs_core.operations.telemetry.telemetry_conf import TelemetryConf
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestCorrection(MRCSTestCase):

    @staticmethod
    def __correction(perform_corrections: bool, world_kph_speed: float, block_offset: float):
        conf = TelemetryConf.default()
        conf.perform_corrections = perform_corrections

        occupant = BlockOccupant(5, Orientation.FORWARDS, 12346.3)

        mpu = MPU('DB59', 5, 'DB', '59', '5901', 'GH', Scale.N,
                  150, 50, 50, None, OrderedDict({}))

        model_ms_speed = round(mpu.scale.model_ms_speed(world_kph_speed), 3)

        odometer = Odometer(mpu, 'BS01', 0.3, 'BS02', Orientation.FORWARDS,
                            Direction.FORWARD, model_ms_speed, 0.290, 12346.0)

        telemetry = MPUTelemetry(mpu.label, odometer.current_block_label, block_offset, world_kph_speed, Heading.UP)

        return Correction.construct(conf, 'BS02', occupant, odometer, telemetry, test_now=12346.4)


    # ----------------------------------------------------------------------------------------------------------------

    def test_construct_STATIONARY(self):
        obj1 = self.__correction(True, 0.0, 0.25)
        self.assertFalse(obj1.is_acceptable)
        self.assertEqual('Correction:{status:STATIONARY, mpu_label:DB59, block_label:BS02, heading:UP{1}, '
                         'world_kph_speed:0.0, distance_delta:0.0, time_delta:0.1}', str(obj1))


    def test_construct_OVERSPEED(self):
        obj1 = self.__correction(True, 30.5, 0.25)
        self.assertFalse(obj1.is_acceptable)
        self.assertEqual('Correction:{status:OVERSPEED, mpu_label:DB59, block_label:BS02, heading:UP{1}, '
                         'world_kph_speed:30.4, distance_delta:0.023, time_delta:0.1}', str(obj1))


    def test_construct_IMPLAUSIBLE(self):
        obj1 = self.__correction(True, 10.5, 0.05)
        self.assertFalse(obj1.is_acceptable)
        self.assertEqual('Correction:{status:IMPLAUSIBLE, mpu_label:DB59, block_label:BS02, heading:UP{1}, '
                         'world_kph_speed:10.7, distance_delta:-0.192, time_delta:0.1}', str(obj1))


    def test_construct_INHIBITED(self):
        obj1 = self.__correction(False, 10.5, 0.25)
        self.assertFalse(obj1.is_acceptable)
        self.assertEqual('Correction:{status:INHIBITED, mpu_label:DB59, block_label:BS02, heading:UP{1}, '
                         'world_kph_speed:10.7, distance_delta:0.008, time_delta:0.1}', str(obj1))


    def test_construct_ACCEPTABLE(self):
        obj1 = self.__correction(True, 10.5, 0.25)
        self.assertTrue(obj1.is_acceptable)
        self.assertEqual('Correction:{status:ACCEPTABLE, mpu_label:DB59, block_label:BS02, heading:UP{1}, '
                         'world_kph_speed:10.7, distance_delta:0.008, time_delta:0.1}', str(obj1))


    def test_json(self):
        obj1 = self.__correction(True, 10.5, 0.25)
        jstr = JSONify.dumps(obj1)
        self.assertEqual('{"type": "Correction", "status": "ACCEPTABLE", "mpu_label": "DB59", '
                         '"block_label": "BS02", "heading": "UP", "world_kph_speed": 10.7, "distance_delta": 0.008, '
                         '"time_delta": 0.1}', jstr)


    def test_json_eq(self):
        obj1 = self.__correction(True, 10.5, 0.25)
        jstr = JSONify.dumps(obj1)
        obj2 = Correction.construct_from_jdict(json.loads(jstr))
        self.assertTrue(obj1 == obj2)


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
