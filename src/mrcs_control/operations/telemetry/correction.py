"""
Created on 1 Jan 2027

@author: Bruno Beloff (bbeloff@me.com)

The distance correction on entry to a new block

{
    "type": "Correction",
    "status": "ACCEPTABLE",
    "mpu_label": "DB59",
    "block_label": "BS02",
    "heading": "UP",
    "world_kph_speed": 10.7,
    "distance_delta": 0.008,
    "time_delta": 0.1
}
"""

import time
from collections import OrderedDict
from enum import StrEnum, unique
from typing import Any, Self

from mrcs_control.operations.telemetry.odometer import Odometer
from mrcs_core.data.json import JSONable
from mrcs_core.equipment.block.block_occupant import BlockOccupant
from mrcs_core.equipment.motive_power_unit.mpu_telemetry import MPUTelemetry
from mrcs_core.navigation.navigation import Heading
from mrcs_core.operations.telemetry.telemetry_conf import TelemetryConf


# --------------------------------------------------------------------------------------------------------------------

@unique
class Status(StrEnum):
    """
    the distance correction on entry to a new block
    """

    STATIONARY = 'STATIONARY'
    OVERSPEED = 'OVERSPEED'
    IMPLAUSIBLE = 'IMPLAUSIBLE'
    INHIBITED = 'INHIBITED'
    ACCEPTABLE = 'ACCEPTABLE'


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def determine(cls, conf: TelemetryConf, odometer: Odometer, telemetry: MPUTelemetry,
                  test_now: float | None = None):
        if odometer.model_ms_speed == 0.0:
            return cls.STATIONARY

        if not odometer.is_slow_moving(conf.detection_speed_limit):
            return cls.OVERSPEED

        if not odometer.is_plausible_transit(telemetry, conf.transit_tolerance, test_now=test_now):
            return cls.IMPLAUSIBLE

        if not conf.perform_corrections:
            return cls.INHIBITED

        return cls.ACCEPTABLE


# --------------------------------------------------------------------------------------------------------------------

class Correction(JSONable):
    """
    An MPU occupant of a block
    """


    @classmethod
    def construct_from_jdict(cls, jdict) -> Self:
        status = jdict.get('status')
        mpu_label = jdict.get('mpu_label')
        block_label = jdict.get('block_label')
        heading = Heading[jdict.get('heading')]  # may raise KeyError
        world_kph_speed = float(jdict.get('world_kph_speed'))
        distance_delta = float(jdict.get('distance_delta'))
        time_delta = float(jdict.get('time_delta'))

        return cls(status, mpu_label, block_label, heading, world_kph_speed, distance_delta, time_delta)


    @classmethod
    def construct(cls, conf: TelemetryConf, block_label: str, occupant: BlockOccupant, odometer: Odometer,
                  telemetry: MPUTelemetry, test_now: float | None = None):
        status = Status.determine(conf, odometer, telemetry, test_now=test_now)
        mpu_label = odometer.mpu.label
        heading = odometer.heading
        world_kph_speed = odometer.world_kph_speed
        distance_delta = odometer.transit_discrepancy(telemetry, test_now=test_now)
        now = time.time() if test_now is None else test_now
        time_delta = now - occupant.rec_time

        return cls(status, mpu_label, block_label, heading, world_kph_speed, distance_delta, time_delta)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, status: Status, mpu_label: str, block_label: str, heading: Heading, world_kph_speed: float,
                 distance_delta: float | None, time_delta: float):
        self.__status = status
        self.__mpu_label = mpu_label
        self.__block_label = block_label
        self.__heading = heading
        self.__world_kph_speed = world_kph_speed
        self.__distance_delta = distance_delta
        self.__time_delta = round(time_delta, 3)


    def __eq__(self, other: Any):
        try:
            return (self.status == other.status and self.mpu_label == other.mpu_label and
                    self.block_label == other.block_label and self.heading == other.heading and
                    self.world_kph_speed == other.world_kph_speed and self.distance_delta == other.distance_delta and
                    self.time_delta == other.time_delta)
        except (AttributeError, TypeError):
            return False


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def is_acceptable(self):
        return self.status == Status.ACCEPTABLE


    # ----------------------------------------------------------------------------------------------------------------

    def as_json(self, **kwargs):
        jdict = OrderedDict()

        jdict['type'] = self.type_name()

        jdict['status'] = self.status
        jdict['mpu_label'] = self.mpu_label
        jdict['block_label'] = self.block_label
        jdict['heading'] = self.heading.name
        jdict['world_kph_speed'] = self.world_kph_speed
        jdict['distance_delta'] = self.distance_delta
        jdict['time_delta'] = self.time_delta

        return jdict


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def status(self):
        return self.__status


    @property
    def mpu_label(self):
        return self.__mpu_label


    @property
    def block_label(self):
        return self.__block_label


    @property
    def heading(self):
        return self.__heading


    @property
    def world_kph_speed(self):
        return self.__world_kph_speed


    @property
    def distance_delta(self):
        return self.__distance_delta


    @property
    def time_delta(self):
        return self.__time_delta


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'Correction:{{status:{self.status}, mpu_label:{self.mpu_label}, block_label:{self.block_label}, '
                f'heading:{self.heading}, world_kph_speed:{self.world_kph_speed}, '
                f'distance_delta:{self.distance_delta}, time_delta:{self.time_delta}}}')
