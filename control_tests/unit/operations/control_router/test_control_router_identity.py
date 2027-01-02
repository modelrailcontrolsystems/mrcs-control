"""
Created on 9 Aug 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/equipment/control_router/test_control_router_identity.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.control_router.control_router_identity import ControlRouterIdentity
from mrcs_core.equipment.block.block_address import BlockAddress
from mrcs_core.equipment.block.block_enums import BlockVoltage
from mrcs_core.equipment.block.block_id import BlockID
from mrcs_core.equipment.block.block_report import BlockOccupancyReport, BlockVoltageReport
from mrcs_core.equipment.control_router.control_router_report import ControlRouterReport
from mrcs_core.equipment.motive_power_unit.mpu_configuration_report import MPUConfigurationReport
from mrcs_core.equipment.motive_power_unit.mpu_decoder_report import MPUDecoderReport
from mrcs_core.equipment.motive_power_unit.mpu_enums import ThrottleSteps
from mrcs_core.equipment.motive_power_unit.mpu_functions import MPUFunctions
from mrcs_core.equipment.track.track_enums import TrackMode
from mrcs_core.equipment.track.track_report import TrackReport
from mrcs_core.equipment.turnout.turnout_enums import TurnoutPosition
from mrcs_core.equipment.turnout.turnout_report import TurnoutReport
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestControlRouterIdentity(MRCSTestCase):

    def test_identity_common(self):
        obj1 = BlockID(BlockAddress(1, 2), 3)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:UNCLASSIFIED{2}}',
                         str(obj2))


    def test_identity_system(self):
        obj1 = ControlRouterReport(1, 2, 3, 4, 5,
                                   6, 7, 8, 9, None)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:SYSTEM{4}}',
                         str(obj2))


    def test_identity_block_cccupancy(self):
        obj1 = BlockOccupancyReport(BlockID(BlockAddress(1, 2), 3), 1, [])
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:BLOCK{7}}',
                         str(obj2))


    def test_identity_block_voltage(self):
        block_id = BlockID(BlockAddress(1, 2), 3)
        rec_time = 1234567.8912

        obj1 = BlockVoltageReport(block_id, BlockVoltage.FREE_NO_VOLTAGE, rec_time)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:BLOCK{7}}',
                         str(obj2))


    def test_identity_mpu_decoder(self):
        obj1 = MPUDecoderReport(1, 2, 3, 4, 5, 6, 1234.5678)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:MPU{9}}',
                         str(obj2))


    def test_identity_mpu_configuration(self):
        obj1 = MPUConfigurationReport(1, MPUFunctions([]), False, ThrottleSteps.STEPS_128,
                                      1, False, False, False)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:MPU{9}}',
                         str(obj2))


    def test_identity_mpu_track(self):
        obj1 = TrackReport(TrackMode.POWER_OFF)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:TRACK{5}}',
                         str(obj2))


    def test_identity_turnout(self):
        obj1 = TurnoutReport(1, TurnoutPosition.P1)
        obj2 = ControlRouterIdentity.broadcast_id(obj1)
        self.assertEqual('EquipmentIdentifier:{equipment_type:CRT, sector_number:None, serial_number:TURNOUT{6}}',
                         str(obj2))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
