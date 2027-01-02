"""
Created on 4 Jul 2026

@author: Bruno Beloff (bbeloff@me.com)

A structured representation of an MPUStatus

{
    "type": "MPUStatus",
    "label": "GW158",
    "addr": 8,
    "functions": "+-+",
    "throttle": 31,
    "reported_speed": 7,
    "world_kph_speed": 3.6,
    "direction": FORWARD
    "rec": 1234.567
}
"""

from typing import Self

from mrcs_control.data.persistence import PersistentObject
from mrcs_control.equipment.motive_power_unit.mpu_status_persistence import MPUStatusPersistence
from mrcs_core.equipment.motive_power_unit.mpu_functions import MPUFunctions
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.navigation.navigation import Direction


# --------------------------------------------------------------------------------------------------------------------

class PersistentMPUStatus(MPUStatus, MPUStatusPersistence, PersistentObject):
    """
    a structured representation of an MPUStatus
    """


    @classmethod
    def type_name(cls) -> str:
        return MPUStatus.type_name()  # Persistent classes are for internal use only - advertise the base class


    @classmethod
    def narrow(cls, mpu: MPUStatus) -> Self:
        return cls(mpu.label, mpu.mpu_address, mpu.functions, mpu.throttle, mpu.reported_speed, mpu.world_kph_speed,
                   mpu.direction, mpu.rec_time)


    @classmethod
    def construct_from_db(cls, row, *child_rows) -> Self:
        label, mpu_address, functions, throttle, reported_speed, world_kph_speed, direction, rec_time = row

        return cls(label, mpu_address, MPUFunctions.construct_from_jdict(functions), throttle, reported_speed,
                   world_kph_speed, Direction[direction], rec_time)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, label: str, mpu_address: int, functions: MPUFunctions, throttle: int, reported_speed: int,
                 world_kph_speed: float, direction: Direction, rec_time: float):
        super().__init__(label, mpu_address, functions, throttle, reported_speed, world_kph_speed, direction, rec_time)


    # ----------------------------------------------------------------------------------------------------------------

    def save(self) -> None:
        type(self).insert(self)


    # ----------------------------------------------------------------------------------------------------------------

    def as_db_insert(self):
        return (self.label, self.mpu_address, self.functions.as_json(), self.throttle, self.reported_speed,
                self.world_kph_speed, self.direction.name, self.rec_time)


    def as_db_update(self):
        raise NotImplementedError('update is provided by MPUConfigurationReport, MPUDecoderReport')
