"""
Created on 11 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A helper class for handling track reports
"""

from typing import Callable

from mrcs_control.equipment.block.persistent_block_status import PersistentBlockStatus
from mrcs_control.equipment.track.persistent_track import PersistentTrack
from mrcs_control.equipment.turnout.persistent_turnout_status import PersistentTurnoutStatus
from mrcs_core.equipment.alert.alert import Alert
from mrcs_core.equipment.alert.alert_enums import Impact, Severity, Subject
from mrcs_core.equipment.block.block_report import BlockOccupancyReport, BlockVoltageReport
from mrcs_core.equipment.track.track_enums import TrackMode
from mrcs_core.equipment.track.track_report import TrackReport
from mrcs_core.equipment.turnout.turnout_report import TurnoutReport
from mrcs_core.messaging.message import Message
from mrcs_core.sys.host import Host


# --------------------------------------------------------------------------------------------------------------------

class TrackHandler(object):
    """
    a helper class for handling track reports
    """


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, publish_update_message: Callable, publish_alert_message: Callable):
        self.__publish_update_message = publish_update_message
        self.__publish_alert_message = publish_alert_message


    # ----------------------------------------------------------------------------------------------------------------

    def handle_control_router_message(self, message: Message):
        body = message.body
        body_type = body.get('type')

        if body_type == BlockOccupancyReport.type_name():
            self.__handle_block_occupancy_report(body)

        elif body_type == TrackReport.type_name():
            self.__handle_track_report(body)

        elif body_type == BlockVoltageReport.type_name():
            self.__handle_block_voltage_report(body)

        elif body_type == TurnoutReport.type_name():
            self.__handle_turnout_report(body)

        else:
            raise ValueError(f'upsupported message:{message}')


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def __handle_block_voltage_report(cls, body):
        report = BlockVoltageReport.construct_from_jdict(body)
        PersistentBlockStatus.update_from_voltage(report)


    def __handle_block_occupancy_report(self, body):
        report = BlockOccupancyReport.construct_from_jdict(body)

        # group 1 replaces the occupants, higher groups add to them - an empty tail adds nothing
        if report.is_empty_tail:
            status = PersistentBlockStatus.find_by_address(report.address)
            if status is None:
                raise KeyError(f'no BlockStatus with address {report.address.shortform}')
        else:
            reset_occupants = report.occupant_group == 1
            status = PersistentBlockStatus.update_from_block_occupancy_report(report, reset_occupants)

        # publish only when the occupants are complete
        # TODO: this is one reason why the occupancy reports must be timestamped!
        if report.is_final_group:
            self.publish_update_message(status)


    def __handle_turnout_report(self, body):
        report = TurnoutReport.construct_from_jdict(body)
        status = PersistentTurnoutStatus.update_from_turnout_report(report)

        self.publish_update_message(status)


    def __handle_track_report(self, body):
        report = PersistentTrack.construct_from_jdict(body)
        report.save(Host)

        self.publish_update_message(report)

        if report.mode == TrackMode.SHORT_CIRCUIT:
            alert = Alert.construct(Severity.HIGH, Impact.GLOBAL, Subject.TRACK, TrackMode.SHORT_CIRCUIT.name)
            self.publish_alert_message(alert)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def publish_update_message(self):
        return self.__publish_update_message


    @property
    def publish_alert_message(self):
        return self.__publish_alert_message
