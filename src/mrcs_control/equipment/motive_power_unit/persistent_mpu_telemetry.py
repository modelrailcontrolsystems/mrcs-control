"""
Created on 7 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A structured representation of an MPUTelemetry
"""

from typing import Self

from mrcs_control.data.persistence import PersistentObject
from mrcs_control.equipment.motive_power_unit.mpu_telemetry_persistence import MPUTelemetryPersistence
from mrcs_core.equipment.motive_power_unit.mpu_telemetry import MPUTelemetry
from mrcs_core.navigation.navigation import Heading


# --------------------------------------------------------------------------------------------------------------------

class PersistentMPUTelemetry(MPUTelemetry, MPUTelemetryPersistence, PersistentObject):
    """
    a structured representation of an MPUTelemetry
    """


    @classmethod
    def type_name(cls) -> str:
        return MPUTelemetry.type_name()  # Persistent classes are for internal use only - advertise the base class


    @classmethod
    def narrow(cls, telemetry: MPUTelemetry) -> Self:
        return cls(telemetry.mpu_label, telemetry.block_label, telemetry.block_offset, telemetry.world_kph_speed,
                   telemetry.heading)


    @classmethod
    def construct_from_db(cls, row, *child_rows) -> Self:
        mpu_label, block_label, block_offset, world_kph_speed, db_heading = row

        heading = Heading[db_heading]

        return cls(mpu_label, block_label, block_offset, world_kph_speed, heading)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, mpu_label: str, block_label: str, block_offset: float, world_kph_speed: float,
                 heading: Heading):
        super().__init__(mpu_label, block_label, block_offset, world_kph_speed, heading)


    # ----------------------------------------------------------------------------------------------------------------

    def save(self) -> None:
        type(self).insert(self)


    # ----------------------------------------------------------------------------------------------------------------

    def as_db_insert(self):
        return self.mpu_label, self.block_label, self.block_offset, self.world_kph_speed, self.heading.name


    def as_db_update(self):
        raise NotImplementedError('only insert is required')
