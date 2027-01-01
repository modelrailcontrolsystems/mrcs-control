"""
Created on 1 Jan 2027

@author: Bruno Beloff (bbeloff@me.com)

A helper class for handling MPU reports
"""

from typing import Callable

from mrcs_control.equipment.motive_power_unit.persistent_mpu_status import PersistentMPUStatus
from mrcs_control.operations.motive_power_unit.mpu_status_filter import MPUStatusFilter
from mrcs_core.equipment.motive_power_unit.mpu_configuration_report import MPUConfigurationReport
from mrcs_core.equipment.motive_power_unit.mpu_decoder_report import MPUDecoderReport
from mrcs_core.inventory.inventory import Inventory
from mrcs_core.messaging.message import Message


# --------------------------------------------------------------------------------------------------------------------

class MPUHandler(object):
    """
    a helper class for handling MPU reports
    """


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, inventory: Inventory, publish_update_message: Callable):
        self.__inventory = inventory
        self.__publish_update_message = publish_update_message

        self.__filter = MPUStatusFilter()


    # ----------------------------------------------------------------------------------------------------------------

    def handle_control_router_message(self, message: Message):
        body = message.body
        body_type = body.get('type')

        if body_type == MPUConfigurationReport.type_name():
            self.__handle_mpu_configuration_report(body)

        elif body_type == MPUDecoderReport.type_name():
            self.__handle_mpu_decoder_report(body)

        else:
            raise ValueError(f'upsupported message:{message}')


    # ----------------------------------------------------------------------------------------------------------------

    def __handle_mpu_configuration_report(self, body):
        report = MPUConfigurationReport.construct_from_jdict(body)
        status = PersistentMPUStatus.update_from_configuration_report(report)

        if self.filter.has_changed(status):
            self.publish_update_message(status)


    def __handle_mpu_decoder_report(self, body):
        report = MPUDecoderReport.construct_from_jdict(body)
        status = PersistentMPUStatus.update_from_decoder_report(report, self.__world_kph_speed(report))

        if self.filter.has_changed(status):
            self.publish_update_message(status)


    # ----------------------------------------------------------------------------------------------------------------

    def __world_kph_speed(self, report: MPUDecoderReport) -> float | None:
        mpu = self.inventory.mpu_by_address(report.mpu_address)
        return None if mpu is None else mpu.world_kph_speed(report.speed)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def publish_update_message(self):
        return self.__publish_update_message


    @property
    def inventory(self):
        return self.__inventory


    @property
    def filter(self):
        return self.__filter


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return f'MPUHandler:{{inventory:{self.inventory}, filter:{self.filter}}}'
