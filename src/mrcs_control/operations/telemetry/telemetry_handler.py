"""
Created on 18 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A helper class for managing telemetry data
"""

from mrcs_control.equipment.block.persistent_block_status import PersistentBlockStatus
from mrcs_control.equipment.motive_power_unit.persistent_mpu_telemetry import PersistentMPUTelemetry
from mrcs_control.equipment.turnout.persistent_turnout_status import PersistentTurnoutStatus
from mrcs_control.operations.route.route_planner import RoutePlanner
from mrcs_control.operations.telemetry.odometer import Odometer
from mrcs_core.equipment.block.block_status import BlockStatus
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.equipment.motive_power_unit.mpu_telemetry import MPUTelemetry
from mrcs_core.equipment.track.track_report import TrackReport
from mrcs_core.equipment.turnout.turnout_status import TurnoutStatus
from mrcs_core.inventory.inventory import Inventory
from mrcs_core.layout.layout import Layout
from mrcs_core.messaging.message import Message
from mrcs_core.navigation.navigation import Heading, Orientation
from mrcs_core.operations.node_command import CommandException
from mrcs_core.operations.telemetry.telemetry_action import TelemetryAction
from mrcs_core.operations.telemetry.telemetry_command import TelemetryCommand
from mrcs_core.operations.telemetry.telemetry_response import TelemetryResponse
from mrcs_core.sys.logging import Logging


# --------------------------------------------------------------------------------------------------------------------

class TelemetryHandler(object):
    """
    a helper class for managing telemetry data
    """


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, layout: Layout, inventory: Inventory):
        self.__layout = layout  # TODO: might not need this
        self.__inventory = inventory

        self.__planner = RoutePlanner.construct(layout)
        self.planner.initialise()

        self.__turnouts: dict[str, TurnoutStatus] = {}
        self.__orientations: dict[int, Orientation] = {}
        self.__odometers: dict[str, Odometer] = {}

        self.__logger = Logging.getLogger()


    # ----------------------------------------------------------------------------------------------------------------

    def init(self):
        for turnout in PersistentTurnoutStatus.find_all():
            self.update_turnout(turnout)

        for block in PersistentBlockStatus.find_all():
            for occupant in block.occupants:
                self.set_orientation(occupant.mpu_address, occupant.orientation)

        self.__odometers = {}


    # ----------------------------------------------------------------------------------------------------------------
    # message handling entry points

    def handle_command_message(self, body) -> TelemetryResponse:
        self.logger.info(f'received command:{body}')
        try:
            command = TelemetryCommand.construct_from_jdict(body)
        except Exception as exc:
            return TelemetryResponse.construct_error(TelemetryAction.UNKNOWN, exc)

        try:
            if command.action == TelemetryAction.PLACE:
                return self.__handle_PLACE(command)

            if command.action == TelemetryAction.LIST_ALL:
                return self.__handle_LIST_ALL(command)

        except Exception as exc:
            return TelemetryResponse.construct_error(command.action, exc)

        raise CommandException(f'unsupported command: {command}')


    def handle_monitor_message(self, message: Message) -> None:
        body = message.body
        body_type = body.get('type')

        if body_type == BlockStatus.type_name():
            self.__handle_BlockStatus(BlockStatus.construct_from_jdict(body))
            return

        if body_type == TurnoutStatus.type_name():
            self.__handle_TurnoutStatus(TurnoutStatus.construct_from_jdict(body))
            return

        if body_type == TrackReport.type_name():
            self.__handle_TrackReport(TrackReport.construct_from_jdict(body))
            return

        if body_type == MPUStatus.type_name():
            self.__handle_MPUStatus(MPUStatus.construct_from_jdict(body))
            return

        self.logger.warning(f'upsupported message:{message}')


    # ----------------------------------------------------------------------------------------------------------------
    # command handling

    def __handle_PLACE(self, command: TelemetryCommand) -> TelemetryResponse:
        self.logger.info(f'command:{command}')

        mpu_label = command.kwarg('mpu_label')
        block_label = command.kwarg('block_label')
        offset = int(command.kwarg('offset'))

        telemetry = PersistentMPUTelemetry(mpu_label, block_label, offset, 0.0, Heading.UNASSIGNED)
        telemetry.save()

        return TelemetryResponse(command.action, payload=telemetry)


    def __handle_LIST_ALL(self, command: TelemetryCommand) -> TelemetryResponse:
        self.logger.info(f'command:{command}')

        mpus = PersistentMPUTelemetry.find_all()

        return TelemetryResponse(command.action, payload=mpus)


    # ----------------------------------------------------------------------------------------------------------------
    # monitor handling

    def __handle_BlockStatus(self, report: BlockStatus) -> None:
        self.logger.info(f'received:{report}')
        for occupant in report.occupants:
            self.set_orientation(occupant.mpu_address, occupant.orientation)


    def __handle_TurnoutStatus(self, report: TurnoutStatus) -> None:
        self.logger.info(f'received:{report}')
        self.update_turnout(report)


    def __handle_TrackReport(self, report: TrackReport) -> None:
        self.logger.info(f'received:{report}')
        # TODO: set speeds to 0 if OFF


    def __handle_MPUStatus(self, mpu_status: MPUStatus) -> None:
        self.logger.info(f'received:{mpu_status}')
        telemetry = PersistentMPUTelemetry.find(mpu_status.label)

        if telemetry is None:
            self.logger.warn(f'no telemetry found for {mpu_status.label}')
            return

        mpu = self.inventory.mpu(mpu_status.label)

        if mpu is None:
            self.logger.warn(f'no MPU found for {mpu_status.label}')
            return

        model_ms_speed = mpu.model_ms_speed(mpu_status.world_kph_speed)

        try:
            self.__odometers[mpu_status.label].update_speed(model_ms_speed)
        except KeyError:
            next_block_label = self.__next_block_label(telemetry, mpu_status)

            if next_block_label is None:
                self.logger.warn(f'no routes to next after block {telemetry.block_label}')
                return

            self.__odometers[mpu_status.label] = Odometer.start(mpu_status.label, telemetry.block_label,
                                                                next_block_label)

        print(f'*** {self.__odometers[mpu_status.label]}')
        # self.set_odometer(odometer)


    def __next_block_label(self, telemetry: MPUTelemetry, mpu_status: MPUStatus) -> str | None:
        orientation = self.get_orientation(mpu_status.mpu_address)
        heading = Heading.for_orientation_direction(orientation, mpu_status.direction)

        routes_to_next_block = self.planner.routes_to_next_block(telemetry.block_label, heading, *self.turnouts)

        if not routes_to_next_block:
            return None

        return routes_to_next_block[0].next_location.block_label


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def layout(self):
        return self.__layout


    @property
    def inventory(self):
        return self.__inventory


    @property
    def planner(self):
        return self.__planner


    @property
    def turnouts(self) -> list[TurnoutStatus]:
        return list(self.__turnouts.values())


    def update_turnout(self, turnout: TurnoutStatus):
        self.__turnouts[turnout.label] = turnout


    def get_orientation(self, mpu_addr: int):
        try:
            return self.__orientations[mpu_addr]
        except KeyError:
            return Orientation.UNKNOWN


    def set_orientation(self, mpu_addr: int, orientation: Orientation):
        self.__orientations[mpu_addr] = orientation


    def get_odometer(self, mpu_label: str) -> Odometer:
        return self.__odometers[mpu_label]  # may raise KeyError


    def set_odometer(self, odometer: Odometer):
        self.__odometers[odometer.mpu_label] = odometer


    @property
    def logger(self):
        return self.__logger


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        turnouts = '{' + ', '.join(f'{key}:{value.position.name}' for key, value in self.__turnouts.items()) + '}'
        orientations = '{' + ', '.join(f'{key}:{value.name}' for key, value in self.__orientations.items()) + '}'
        odometers = '[' + ', '.join(map(str, sorted(self.__odometers.values()))) + ']'

        return f'TelemetryHandler:{{turnouts:{turnouts}, orientations:{orientations}, odometers:{odometers}}}'
