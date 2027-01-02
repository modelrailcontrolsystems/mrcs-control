"""
Created on 6 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/telemetry/test_odometer.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import math
import unittest
from collections import OrderedDict

from mrcs_control.equipment.motive_power_unit.persistent_mpu_telemetry import PersistentMPUTelemetry
from mrcs_control.operations.telemetry.odometer import Odometer
from mrcs_core.data.scale import Scale
from mrcs_core.equipment.motive_power_unit.mpu_functions import MPUFunctions
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.equipment.turnout.turnout_configuration import TurnoutConfiguration
from mrcs_core.inventory.motive_power_unit.mpu import MPU
from mrcs_core.inventory.motive_power_unit.speed_curve import SpeedCurve, SpeedCurvePoint
from mrcs_core.layout.route.route_to_next import RouteToNext
from mrcs_core.layout.segment.segment_location import SegmentLocation
from mrcs_core.navigation.navigation import Direction, Heading, Orientation
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestOdometer(MRCSTestCase):
    """
    the MPU is asymmetrical: dof is 20 mm and dor is 30 mm
    at N scale, a world speed of 53.28 kph is a model speed of 0.1 m/s
    """

    __START = 1797684160.778


    @classmethod
    def __mpu(cls):
        speed_curve = SpeedCurve(SpeedCurvePoint(1.0, 1.304), SpeedCurvePoint(100.0, 73.683))
        return MPU('EMT', 3, 'Test', '08', '08908', 'GF', Scale.N, 63, 20, 30, speed_curve, OrderedDict())


    @classmethod
    def __mpu_status(cls, model_ms_speed: float, direction: Direction):
        world_kph_speed = round(model_ms_speed * 532.8, 2)
        return MPUStatus('EMT', 3, MPUFunctions([]), 0, 0, world_kph_speed,
                         direction, 1234.5678)


    @classmethod
    def __telemetry(cls, block_offset: float):
        return PersistentMPUTelemetry('EMT', 'BLK1', block_offset, 0.0, Heading.UNASSIGNED)


    @classmethod
    def __route(cls, heading: Heading, length: int, next_block_label: str | None):
        next_location = None if next_block_label is None else SegmentLocation(next_block_label, 'SG01')
        return RouteToNext(heading, length, TurnoutConfiguration.construct_from_turnouts(), next_location)


    @classmethod
    def __moving(cls, orientation: Orientation, direction: Direction):
        return Odometer(cls.__mpu(), 'BLK1', 0.6, 'BLK2', orientation, direction, 0.1, 0.0, cls.__START)


    # ----------------------------------------------------------------------------------------------------------------

    def test_construct(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.5, 'BLK2', Orientation.FORWARDS, Direction.UNKNOWN,
                        0.0, 0.0, self.__START)
        self.assertEqual('Odometer:{mpu:EMT, current_block_label:BLK1, current_block_length:0.5, '
                         'next_block_label:BLK2, orientation:FORWARDS{0x02}, direction:UNKNOWN{2}, '
                         'model_ms_speed:0.0, distance:0.0, rec_time:1797684160.778}', str(obj1))


    def test_construct_initial(self):
        obj1 = Odometer.construct(self.__mpu(), 'BLK1', Orientation.FORWARDS)
        self.assertEqual('EMT', obj1.mpu.label)
        self.assertEqual('BLK1', obj1.current_block_label)
        self.assertEqual(None, obj1.next_block_label)
        self.assertEqual(None, obj1.current_block_length)
        self.assertEqual(Direction.UNKNOWN, obj1.direction)
        self.assertEqual(Heading.UNASSIGNED, obj1.heading)
        self.assertEqual(0.0, obj1.model_ms_speed)
        self.assertEqual(0.0, obj1.distance)


    def test_eq(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        obj2 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        self.assertTrue(obj1 == obj2)


    def test_neq(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        obj2 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        obj2.status_update(self.__mpu_status(0.1, Direction.FORWARD), test_now=self.__START + 10)
        self.assertFalse(obj1 == obj2)


    # ----------------------------------------------------------------------------------------------------------------
    # heading

    def test_heading_unknown_orientation(self):
        obj1 = self.__moving(Orientation.UNKNOWN, Direction.FORWARD)
        self.assertEqual(Heading.UNASSIGNED, obj1.heading)


    def test_set_orientation(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        self.assertEqual(Heading.UP, obj1.heading)

        obj1.orientation = Orientation.BACKWARDS
        self.assertEqual(Orientation.BACKWARDS, obj1.orientation)
        self.assertEqual(Heading.DOWN, obj1.heading)


    # ----------------------------------------------------------------------------------------------------------------
    # status updates

    def test_status_update_up(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.2, Direction.FORWARD), self.__telemetry(0.2),
                                                 test_now=self.__START + 10)

        self.assertEqual(Direction.FORWARD, obj1.direction)
        self.assertEqual(0.2, obj1.model_ms_speed)
        self.assertEqual(0.0, obj1.distance)  # reset after telemetry
        self.assertEqual('BLK1', telemetry.block_label)
        self.assertEqual(1.7, telemetry.block_offset)  # 0.2 + 0.15 x 10
        self.assertEqual(Heading.UP, telemetry.heading)


    def test_status_update_speed_unrounded(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS,
                        Direction.FORWARD, 0.0, 0.0, self.__START)
        mpu_status = MPUStatus('EMT', 3, MPUFunctions([]), 0, 0, 9.2,
                               Direction.FORWARD, 1234.5678)

        obj1.status_update_telemetry(mpu_status, self.__telemetry(0.2), test_now=self.__START)

        # at N scale, rounding the model speed to the mm/s would give 0.017 m/s - a world speed of 9.1 kph
        telemetry = obj1.status_update_telemetry(mpu_status, self.__telemetry(0.2), test_now=self.__START + 100)

        self.assertEqual(9.2, obj1.world_kph_speed)
        self.assertEqual(9.2, telemetry.world_kph_speed)
        self.assertEqual(1.927, telemetry.block_offset)  # 0.2 + 0.017267 x 100


    def test_status_update_down(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.2, Direction.REVERSE), self.__telemetry(2.0),
                                                 test_now=self.__START + 10)

        self.assertEqual(Direction.REVERSE, obj1.direction)
        self.assertEqual(0.5, telemetry.block_offset)  # 2.0 - 0.15 x 10
        self.assertEqual(Heading.DOWN, telemetry.heading)


    def test_status_update_from_stationary(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS, Direction.UNKNOWN,
                        0.0, 0.0, self.__START)

        # the MPU starts moving at the time of the status, however long it was stationary
        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.1, Direction.REVERSE), self.__telemetry(0.2),
                                                 test_now=self.__START + 60)

        self.assertEqual(Direction.REVERSE, obj1.direction)  # adopted
        self.assertEqual(0.1, obj1.model_ms_speed)
        self.assertEqual(round(self.__START + 60, 3), obj1.rec_time)
        self.assertEqual(0.2, telemetry.block_offset)  # no distance
        self.assertEqual(Heading.DOWN, telemetry.heading)


    def test_status_update_reversal(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 6.0, 'BLK2', Orientation.FORWARDS, Direction.UNKNOWN,
                        0.0, 0.0, self.__START)
        telemetry = self.__telemetry(1.0)

        # (time, model speed, throttle direction, expected motion direction, expected offset, expected heading)
        steps = [
            (1, 0.0, Direction.FORWARD, Direction.FORWARD, 1.0, Heading.UP),  # stationary - adopt
            (11, 0.2, Direction.FORWARD, Direction.FORWARD, 1.0, Heading.UP),  # starts moving - no distance
            (21, 0.1, Direction.REVERSE, Direction.FORWARD, 2.5, Heading.UP),  # throttle reversed - + 0.15 x 10
            (31, 0.0, Direction.REVERSE, Direction.FORWARD, 3.0, Heading.UP),  # reaches zero - + 0.05 x 10
            (41, 0.1, Direction.REVERSE, Direction.REVERSE, 3.0, Heading.DOWN),  # starts moving - adopt
            (51, 0.1, Direction.REVERSE, Direction.REVERSE, 2.0, Heading.DOWN),  # - 0.1 x 10
        ]

        for seconds, speed, throttle_direction, direction, block_offset, heading in steps:
            with self.subTest(seconds=seconds):
                telemetry = obj1.status_update_telemetry(self.__mpu_status(speed, throttle_direction), telemetry,
                                                         test_now=self.__START + seconds)

                self.assertEqual(direction, obj1.direction)
                self.assertEqual(block_offset, telemetry.block_offset)
                self.assertEqual(heading, telemetry.heading)


    # ----------------------------------------------------------------------------------------------------------------
    # timed reports - a moving MPU reports at least every reporting interval

    def test_is_report_due(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        self.assertFalse(obj1.is_report_due(1.0, test_now=self.__START + 0.9))
        self.assertTrue(obj1.is_report_due(1.0, test_now=self.__START + 1.0))
        self.assertTrue(obj1.is_report_due(1.0, test_now=self.__START + 1.5))


    def test_is_report_due_stationary(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS, Direction.FORWARD,
                        0.0, 0.0, self.__START)

        self.assertFalse(obj1.is_report_due(1.0, test_now=self.__START + 60))


    def test_is_report_due_after_status(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        obj1.status_update(self.__mpu_status(0.1, Direction.FORWARD), test_now=self.__START + 0.5)

        self.assertFalse(obj1.is_report_due(1.0, test_now=self.__START + 1.0))  # any report resets the clock
        self.assertTrue(obj1.is_report_due(1.0, test_now=self.__START + 1.5))


    def test_timed_update_up(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.timed_update_telemetry(self.__telemetry(0.2), test_now=self.__START + 1)

        self.assertEqual(0.1, obj1.model_ms_speed)  # unchanged
        self.assertEqual(Direction.FORWARD, obj1.direction)  # unchanged
        self.assertEqual(0.0, obj1.distance)  # reset after telemetry
        self.assertEqual(round(self.__START + 1, 3), obj1.rec_time)

        self.assertEqual('BLK1', telemetry.block_label)
        self.assertEqual(0.3, telemetry.block_offset)  # 0.2 + 0.1 x 1
        self.assertEqual(53.3, telemetry.world_kph_speed)
        self.assertEqual(Heading.UP, telemetry.heading)


    def test_timed_update_down(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.timed_update_telemetry(self.__telemetry(1.0), test_now=self.__START + 1)

        self.assertEqual(0.9, telemetry.block_offset)  # 1.0 - 0.1 x 1
        self.assertEqual(Heading.DOWN, telemetry.heading)


    def test_timed_updates_slow_up(self):
        # 0.003 m/s at 100 ms intervals - each interval is 0.0003 m, which rounds to 0.0 - the remainder is carried
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS, Direction.FORWARD,
                        0.003, 0.0, self.__START)
        telemetry = self.__telemetry(0.2)

        offsets = []
        for i in range(1, 11):
            telemetry = obj1.timed_update_telemetry(telemetry, test_now=self.__START + i * 0.1)
            offsets.append(telemetry.block_offset)

        self.assertEqual(0.2, offsets[0])  # 0.0003 - unchanged telemetry
        self.assertEqual(0.201, offsets[3])  # 0.0012 - first mm
        self.assertEqual(0.203, offsets[9])  # 0.003 x 1.0 - nothing lost
        self.assertEqual(0.0, round(obj1.distance, 6))


    def test_timed_updates_slow_down(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS, Direction.REVERSE,
                        0.003, 0.0, self.__START)
        telemetry = self.__telemetry(0.5)

        for i in range(1, 11):
            telemetry = obj1.timed_update_telemetry(telemetry, test_now=self.__START + i * 0.1)

        self.assertEqual(0.497, telemetry.block_offset)  # 0.5 - 0.003 x 1.0
        self.assertEqual(Heading.DOWN, telemetry.heading)


    def test_timed_update_unchanged(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS, Direction.FORWARD,
                        0.003, 0.0, self.__START)
        initial = obj1.timed_update_telemetry(self.__telemetry(0.2), test_now=self.__START)

        telemetry = obj1.timed_update_telemetry(initial, test_now=self.__START + 0.1)
        self.assertEqual(initial, telemetry)  # nothing to save or publish


    def test_timed_updates_then_status(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.timed_update_telemetry(self.__telemetry(0.2), test_now=self.__START + 1)
        telemetry = obj1.timed_update_telemetry(telemetry, test_now=self.__START + 2)
        self.assertEqual(0.4, telemetry.block_offset)  # 0.2 + 0.1 x 2

        # the status averages from the last timed update
        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.2, Direction.FORWARD), telemetry,
                                                 test_now=self.__START + 2.5)
        self.assertEqual(0.475, telemetry.block_offset)  # 0.4 + 0.15 x 0.5


    # ----------------------------------------------------------------------------------------------------------------
    # track power off - the MPU travels at its current speed until the power goes off, then stops

    def test_power_off_up(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.power_off_telemetry(self.__telemetry(0.2), test_now=self.__START + 5)

        self.assertEqual(0.0, obj1.model_ms_speed)
        self.assertEqual(0.0, obj1.distance)  # reset after telemetry
        self.assertEqual(round(self.__START + 5, 3), obj1.rec_time)
        self.assertEqual(Direction.FORWARD, obj1.direction)  # unchanged until the next status

        self.assertEqual('BLK1', telemetry.block_label)
        self.assertEqual(0.7, telemetry.block_offset)  # 0.2 + 0.1 x 5
        self.assertEqual(0.0, telemetry.world_kph_speed)
        self.assertEqual(Heading.UP, telemetry.heading)


    def test_power_off_down(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.power_off_telemetry(self.__telemetry(1.0), test_now=self.__START + 5)

        self.assertEqual(0.5, telemetry.block_offset)  # 1.0 - 0.1 x 5
        self.assertEqual(0.0, telemetry.world_kph_speed)
        self.assertEqual(Heading.DOWN, telemetry.heading)


    def test_power_off_then_status(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        telemetry = obj1.power_off_telemetry(self.__telemetry(0.2), test_now=self.__START + 5)

        # power restored - stationary, so the throttle direction is adopted, and no distance is travelled
        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.1, Direction.REVERSE), telemetry,
                                                 test_now=self.__START + 65)

        self.assertEqual(Direction.REVERSE, obj1.direction)
        self.assertEqual(0.7, telemetry.block_offset)
        self.assertEqual(Heading.DOWN, telemetry.heading)

        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.1, Direction.REVERSE), telemetry,
                                                 test_now=self.__START + 75)

        self.assertEqual(-0.3, telemetry.block_offset)  # 0.7 - 0.1 x 10


    # ----------------------------------------------------------------------------------------------------------------
    # route updates

    def test_route_update(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        obj1.route_update(self.__route(Heading.UP, 571, 'BLK3'))
        self.assertEqual('BLK3', obj1.next_block_label)
        self.assertEqual(0.571, obj1.current_block_length)

        obj1.route_update(self.__route(Heading.UP, 145, None))  # terminal block
        self.assertEqual(None, obj1.next_block_label)
        self.assertEqual(0.145, obj1.current_block_length)

        obj1.route_update(None)  # no route
        self.assertEqual(None, obj1.next_block_label)
        self.assertEqual(None, obj1.current_block_length)


    # ----------------------------------------------------------------------------------------------------------------
    # plausible transits - the block length is 0.6 m, and the speed is 0.1 m/s

    def test_transit_discrepancy_up(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        # detected when the centre is dof short of the end of the block: 0.6 - 0.02
        self.assertEqual(0.0, obj1.transit_discrepancy(self.__telemetry(0.58), test_now=self.__START))
        self.assertEqual(0.0, obj1.transit_discrepancy(self.__telemetry(0.48), test_now=self.__START + 1))  # projected
        self.assertEqual(0.02, obj1.transit_discrepancy(self.__telemetry(0.6), test_now=self.__START))  # over
        self.assertEqual(-0.05, obj1.transit_discrepancy(self.__telemetry(0.48), test_now=self.__START + 0.5))  # under


    def test_transit_discrepancy_up_reverse(self):
        obj1 = self.__moving(Orientation.BACKWARDS, Direction.REVERSE)

        # detected when the centre is dor short of the end of the block: 0.6 - 0.03
        self.assertEqual(0.0, obj1.transit_discrepancy(self.__telemetry(0.57), test_now=self.__START))


    def test_transit_discrepancy_down(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        # detected when the centre is dor short of the start of the block
        self.assertEqual(0.0, obj1.transit_discrepancy(self.__telemetry(0.03), test_now=self.__START))
        self.assertEqual(0.0, obj1.transit_discrepancy(self.__telemetry(0.13), test_now=self.__START + 1))  # projected
        self.assertEqual(0.02, obj1.transit_discrepancy(self.__telemetry(0.01), test_now=self.__START))  # over
        self.assertEqual(-0.05, obj1.transit_discrepancy(self.__telemetry(0.13), test_now=self.__START + 0.5))  # under


    def test_transit_discrepancy_down_forward(self):
        obj1 = self.__moving(Orientation.BACKWARDS, Direction.FORWARD)

        # detected when the centre is dof short of the start of the block
        self.assertEqual(0.0, obj1.transit_discrepancy(self.__telemetry(0.02), test_now=self.__START))


    def test_transit_discrepancy_unknown(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        self.assertIsNone(obj1.transit_discrepancy(None, test_now=self.__START))

        telemetry = PersistentMPUTelemetry('EMT', 'BLK9', 0.58, 0.0, Heading.UP)  # another block
        self.assertIsNone(obj1.transit_discrepancy(telemetry, test_now=self.__START))

        obj1.route_update(None)  # length unknown
        self.assertIsNone(obj1.transit_discrepancy(self.__telemetry(0.58), test_now=self.__START))


    def test_is_plausible_transit(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        self.assertTrue(obj1.is_plausible_transit(self.__telemetry(0.58), 0.02, test_now=self.__START))
        self.assertTrue(obj1.is_plausible_transit(self.__telemetry(0.56), 0.02, test_now=self.__START))
        self.assertTrue(obj1.is_plausible_transit(self.__telemetry(0.6), 0.02, test_now=self.__START))
        self.assertFalse(obj1.is_plausible_transit(self.__telemetry(0.559), 0.02, test_now=self.__START))
        self.assertFalse(obj1.is_plausible_transit(self.__telemetry(0.601), 0.02, test_now=self.__START))


    def test_is_plausible_transit_position_unknown(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        self.assertFalse(obj1.is_plausible_transit(None, 0.02, test_now=self.__START))


    def test_is_plausible_transit_phantom(self):
        # EMT is moving DOWN in the middle of BLK1 - an MPU straddling the boundary reports it in the next block
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        self.assertFalse(obj1.is_plausible_transit(self.__telemetry(0.4), 0.05, test_now=self.__START + 1))


    def test_block_offset_no_negative_zero(self):
        # going DOWN, 0.0001 - 0.0003 rounds to -0.0, which should be reported as 0.0
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.timed_update_telemetry(self.__telemetry(0.0001), test_now=self.__START + 0.003)
        self.assertEqual(0.0, telemetry.block_offset)
        self.assertEqual(1.0, math.copysign(1.0, telemetry.block_offset))


    # ----------------------------------------------------------------------------------------------------------------
    # speed

    def test_world_kph_speed(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        self.assertEqual(53.3, obj1.world_kph_speed)  # 0.1 m/s at N scale


    def test_is_slow_moving(self):
        # (model speed, expected) - the speed limit is a world speed of 10 kph, a model speed of about 0.0188 m/s
        cases = [
            (0.0, False),  # stationary
            (0.01, True),
            (0.018, True),
            (0.02, False),
            (0.1, False),
        ]

        for model_ms_speed, expected in cases:
            with self.subTest(model_ms_speed=model_ms_speed):
                obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, 'BLK2', Orientation.FORWARDS, Direction.FORWARD,
                                model_ms_speed, 0.0, self.__START)
                self.assertEqual(expected, obj1.is_slow_moving(10.0))


    # ----------------------------------------------------------------------------------------------------------------
    # detection - the leading end is detected in the next block, and the offset is corrected to the transit point

    def test_detection_up_forward(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.correction_on_detection(self.__telemetry(0.55), test_now=self.__START + 0.5)

        self.assertEqual('BLK1', telemetry.block_label)  # the centre is still in the current block
        self.assertEqual(0.58, telemetry.block_offset)  # length - dof
        self.assertEqual(Heading.UP, telemetry.heading)

        self.assertEqual('BLK1', obj1.current_block_label)
        self.assertEqual('BLK2', obj1.next_block_label)
        self.assertEqual(0.0, obj1.distance)
        self.assertEqual(round(self.__START + 0.5, 3), obj1.rec_time)


    def test_detection_up_reverse(self):
        obj1 = self.__moving(Orientation.BACKWARDS, Direction.REVERSE)

        telemetry = obj1.correction_on_detection(self.__telemetry(0.55), test_now=self.__START + 0.5)
        self.assertEqual(0.57, telemetry.block_offset)  # length - dor


    def test_detection_down_reverse(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.correction_on_detection(self.__telemetry(0.05), test_now=self.__START + 0.5)
        self.assertEqual(0.03, telemetry.block_offset)  # dor
        self.assertEqual(Heading.DOWN, telemetry.heading)


    def test_detection_down_forward(self):
        obj1 = self.__moving(Orientation.BACKWARDS, Direction.FORWARD)

        telemetry = obj1.correction_on_detection(self.__telemetry(0.05), test_now=self.__START + 0.5)
        self.assertEqual(0.02, telemetry.block_offset)  # dof


    def test_detection_transit_point_unknown(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        obj1.route_update(None)  # length unknown

        telemetry = obj1.correction_on_detection(self.__telemetry(0.55), test_now=self.__START + 0.5)
        self.assertEqual(0.6, telemetry.block_offset)  # not corrected: 0.55 + 0.1 x 0.5


    # ----------------------------------------------------------------------------------------------------------------
    # block crossing - the centre crosses the boundary, as estimated by the odometer

    def test_has_crossed_boundary_up(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        self.assertFalse(obj1.has_crossed_boundary(self.__telemetry(0.6)))
        self.assertTrue(obj1.has_crossed_boundary(self.__telemetry(0.601)))


    def test_has_crossed_boundary_down(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        self.assertFalse(obj1.has_crossed_boundary(self.__telemetry(0.0)))
        self.assertTrue(obj1.has_crossed_boundary(self.__telemetry(-0.001)))
        self.assertFalse(obj1.has_crossed_boundary(self.__telemetry(0.7)))  # the up boundary is behind


    def test_has_crossed_boundary_unknown(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)
        obj1.route_update(None)  # no next block, length unknown

        self.assertFalse(obj1.has_crossed_boundary(self.__telemetry(0.7)))
        self.assertFalse(obj1.has_crossed_boundary(self.__telemetry(-0.1)))


    def test_block_crossing_up(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.block_crossing_telemetry(self.__telemetry(0.62), self.__route(Heading.UP, 500, 'BLK3'))

        self.assertEqual('BLK2', telemetry.block_label)
        self.assertEqual(0.02, telemetry.block_offset)  # 0.62 - 0.6
        self.assertEqual(Heading.UP, telemetry.heading)

        self.assertEqual('BLK2', obj1.current_block_label)
        self.assertEqual('BLK3', obj1.next_block_label)
        self.assertEqual(0.5, obj1.current_block_length)


    def test_block_crossing_down(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.block_crossing_telemetry(self.__telemetry(-0.05), self.__route(Heading.DOWN, 562, 'BLK3'))

        self.assertEqual('BLK2', telemetry.block_label)
        self.assertEqual(0.512, telemetry.block_offset)  # 0.562 - 0.05
        self.assertEqual(0.562, obj1.current_block_length)


    def test_block_crossing_down_terminal(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.block_crossing_telemetry(self.__telemetry(-0.05), self.__route(Heading.DOWN, 140, None))

        self.assertEqual(0.09, telemetry.block_offset)  # 0.14 - 0.05
        self.assertEqual(None, obj1.next_block_label)


    def test_block_crossing_down_blocked(self):
        obj1 = self.__moving(Orientation.FORWARDS, Direction.REVERSE)

        telemetry = obj1.block_crossing_telemetry(self.__telemetry(-0.05), None)

        self.assertEqual(-0.05, telemetry.block_offset)  # length unknown - taken as zero
        self.assertEqual(None, obj1.next_block_label)
        self.assertEqual(None, obj1.current_block_length)


    def test_block_crossing_no_next_block(self):
        obj1 = Odometer(self.__mpu(), 'BLK1', 0.6, None, Orientation.FORWARDS, Direction.FORWARD,
                        0.1, 0.0, self.__START)

        with self.assertRaises(RuntimeError):
            obj1.block_crossing_telemetry(self.__telemetry(0.62), self.__route(Heading.UP, 500, 'BLK3'))


    def test_straddle_and_reverse(self):
        # UP into BLK2 until the centre has crossed, then stop and reverse - BLK1 still reports the MPU, so there is
        # no detection, and the crossing back into BLK1 is estimated by the odometer
        obj1 = self.__moving(Orientation.FORWARDS, Direction.FORWARD)

        telemetry = obj1.correction_on_detection(self.__telemetry(0.57), test_now=self.__START + 1)
        self.assertEqual(('BLK1', 0.58), (telemetry.block_label, telemetry.block_offset))

        telemetry = obj1.timed_update_telemetry(telemetry, test_now=self.__START + 1.5)  # + 0.05
        self.assertTrue(obj1.has_crossed_boundary(telemetry))

        telemetry = obj1.block_crossing_telemetry(telemetry, self.__route(Heading.UP, 500, 'BLK3'))
        self.assertEqual(('BLK2', 0.03), (telemetry.block_label, telemetry.block_offset))

        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.0, Direction.FORWARD), telemetry,
                                                 test_now=self.__START + 1.6)  # + 0.005
        self.assertEqual(0.035, telemetry.block_offset)

        # reverse - the route from BLK2 heading DOWN leads back to BLK1, whose length is 0.6
        telemetry = obj1.status_update_telemetry(self.__mpu_status(0.1, Direction.REVERSE), telemetry,
                                                 test_now=self.__START + 5)  # starts moving
        obj1.route_update(self.__route(Heading.DOWN, 500, 'BLK1'))
        self.assertEqual(Heading.DOWN, obj1.heading)
        self.assertFalse(obj1.has_crossed_boundary(telemetry))

        telemetry = obj1.timed_update_telemetry(telemetry, test_now=self.__START + 6)  # - 0.1
        self.assertEqual(('BLK2', -0.065), (telemetry.block_label, telemetry.block_offset))
        self.assertTrue(obj1.has_crossed_boundary(telemetry))

        telemetry = obj1.block_crossing_telemetry(telemetry, self.__route(Heading.DOWN, 600, 'BLK0'))
        self.assertEqual(('BLK1', 0.535), (telemetry.block_label, telemetry.block_offset))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
