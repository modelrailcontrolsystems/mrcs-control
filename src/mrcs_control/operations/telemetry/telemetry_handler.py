"""
Created on 18 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A helper class for managing telemetry data

The odometer is corrected by a detector only when the MPU is newly listed in its next block, is moving at or below
the detection speed limit, and its estimated position is within the transit tolerance of the detection point - an
MPU listed elsewhere is a phantom, caused by another MPU straddling a block boundary.
"""

from typing import Callable, Self

from mrcs_control.equipment.block.persistent_block_status import PersistentBlockStatus
from mrcs_control.equipment.motive_power_unit.persistent_mpu_status import PersistentMPUStatus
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
from mrcs_core.layout.route.route_to_next import RouteToNext
from mrcs_core.messaging.message import Message
from mrcs_core.navigation.navigation import Heading, Orientation
from mrcs_core.operations.node_command import CommandException
from mrcs_core.operations.telemetry.telemetry_action import TelemetryAction
from mrcs_core.operations.telemetry.telemetry_command import TelemetryCommand
from mrcs_core.operations.telemetry.telemetry_conf import TelemetryConf
from mrcs_core.operations.telemetry.telemetry_response import TelemetryResponse
from mrcs_core.sys.logging import Logging


# --------------------------------------------------------------------------------------------------------------------

class TelemetryHandler(object):
    """
    a helper class for managing telemetry data
    """


    @classmethod
    def construct(cls, conf: TelemetryConf, layout: Layout, inventory: Inventory,
                  publish_update_message: Callable) -> Self:
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        return cls(conf, planner, inventory, publish_update_message)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, conf: TelemetryConf, planner: RoutePlanner, inventory: Inventory,
                 publish_update_message: Callable):
        self.__conf = conf
        self.__planner = planner
        self.__inventory = inventory
        self.__publish_update_message = publish_update_message

        self.__turnouts: dict[str, TurnoutStatus] = {}
        self.__orientations: dict[int, Orientation] = {}
        self.__occupants: dict[str, set[int]] = {}  # the MPU addresses last reported in each block
        self.__odometers: dict[int, Odometer] = {}

        self.__logger = Logging.getLogger()


    # ----------------------------------------------------------------------------------------------------------------

    def init(self):
        for turnout in PersistentTurnoutStatus.find_all():
            self.update_turnout(turnout)

        for block in PersistentBlockStatus.find_all():
            self.update_occupants(block)

            for occupant in block.occupants:
                self.set_orientation(occupant.mpu_address, occupant.orientation)

        for telemetry in PersistentMPUTelemetry.find_all():
            self.initialise_odometer(telemetry)


    # ----------------------------------------------------------------------------------------------------------------
    # message handling entry points

    def handle_command_message(self, body) -> TelemetryResponse:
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

        raise CommandException(f'handle_command_message - unsupported command: {command}')


    def handle_monitor_message(self, message: Message) -> None:
        body = message.body
        body_type = body.get('type')

        if body_type == BlockStatus.type_name():
            self.__handle_BlockStatus(BlockStatus.construct_from_jdict(body))
            return

        if body_type == MPUStatus.type_name():
            self.__handle_MPUStatus(MPUStatus.construct_from_jdict(body))
            return

        if body_type == TurnoutStatus.type_name():
            self.__handle_TurnoutStatus(TurnoutStatus.construct_from_jdict(body))
            return

        if body_type == TrackReport.type_name():
            self.__handle_TrackReport(TrackReport.construct_from_jdict(body))
            return

        raise CommandException(f'handle_monitor_message - upsupported message:{message}')


    def handle_timer(self, reporting_interval: float) -> None:
        """
        reporting_interval is in seconds - a moving MPU reports at least this often, even if its status is unchanged
        """
        for odometer in self.__odometers.values():
            if not odometer.is_report_due(reporting_interval):
                continue

            existing_telemetry = PersistentMPUTelemetry.find(odometer.mpu.label)
            if existing_telemetry is None:
                self.logger.warning(f'no existing telemetry found for {odometer.mpu.label}')
                continue

            new_telementry = odometer.timed_update_telemetry(existing_telemetry)
            odometer.route_update(self.__route_to_next(odometer.current_block_label, odometer.heading))

            new_telementry = self.__block_crossing(odometer, new_telementry)
            self.__save_and_publish_changes(existing_telemetry, new_telementry)


    # ----------------------------------------------------------------------------------------------------------------
    # command handling

    def __handle_PLACE(self, command: TelemetryCommand) -> TelemetryResponse:
        self.logger.info(f'handle_PLACE:{command}')

        mpu_label = command.kwarg('mpu_label')
        block_label = command.kwarg('block_label')
        block_offset = float(command.kwarg('offset'))

        telemetry = PersistentMPUTelemetry(mpu_label, block_label, block_offset, 0.0, Heading.UNASSIGNED)
        telemetry.save()

        self.initialise_odometer(telemetry)

        return TelemetryResponse(command.action, payload=telemetry)


    def __handle_LIST_ALL(self, command: TelemetryCommand) -> TelemetryResponse:
        self.logger.info(f'handle_LIST_ALL:{command}')

        mpus = PersistentMPUTelemetry.find_all()

        return TelemetryResponse(command.action, payload=mpus)


    # ----------------------------------------------------------------------------------------------------------------
    # monitor handling

    def __handle_BlockStatus(self, block_status: BlockStatus) -> None:
        self.logger.info(f'handle_BlockStatus:{block_status}')

        previous_occupants = self.get_occupants(block_status.label)
        self.update_occupants(block_status)

        for occupant in block_status.occupants:
            try:
                odometer = self.get_odometer(occupant.mpu_address)
            except KeyError:
                raise KeyError(f'no odometer found for MPU {occupant.mpu_address}')

            # orientation - may change on a turntable or reversing loop
            if occupant.orientation.is_known():
                self.set_orientation(occupant.mpu_address, occupant.orientation)
                odometer.orientation = occupant.orientation

            # an MPU already listed has already been detected - it is listed again when the occupants change
            if occupant.mpu_address in previous_occupants:
                continue

            if odometer.next_block_label != block_status.label:
                continue

            # the leading pickup of the MPU has been detected in the next block
            existing_telemetry = PersistentMPUTelemetry.find(odometer.mpu.label)
            if existing_telemetry is None:
                self.logger.warning(f'no existing telemetry found for {odometer.mpu.label}')
                continue

            discrepancy = odometer.transit_discrepancy(existing_telemetry)
            detection = (f'{odometer.mpu.label} into {block_status.label} - heading:{odometer.heading.name}, '
                         f'world_kph_speed:{odometer.world_kph_speed}, discrepancy:{discrepancy}')

            # a stationary MPU cannot cross a boundary - this is a phantom from an MPU straddling a boundary
            if odometer.model_ms_speed == 0.0:
                self.logger.info(f'--- correction rejected - stationary: {detection}')
                continue

            # correct only at low speed - a correction at speed locks in the lag of the reported speed
            if not odometer.is_slow_moving(self.conf.detection_speed_limit):
                self.logger.info(f'--- correction rejected - above detection speed limit: {detection}')
                continue

            # reject phantom transits - an MPU straddling a boundary bridges the detectors of its blocks
            if not odometer.is_plausible_transit(existing_telemetry, self.conf.transit_tolerance):
                self.logger.info(f'--- correction rejected - implausible transit: {detection}')
                continue

            if not self.conf.perform_corrections:
                self.logger.info(f'--- correction inhibited: {detection}')
                continue

            self.logger.info(f'+++ correction applied: {detection}')

            new_telementry = odometer.correction_on_detection(existing_telemetry)
            new_telementry = self.__block_crossing(odometer, new_telementry)

            self.__save_and_publish_changes(existing_telemetry, new_telementry)


    def __handle_MPUStatus(self, mpu_status: MPUStatus) -> None:
        self.logger.info(f'handle_MPUStatus:{mpu_status}')

        odometer = self.get_odometer(mpu_status.mpu_address)

        existing_telemetry = PersistentMPUTelemetry.find(mpu_status.label)
        if existing_telemetry is None:
            raise KeyError(f'no existing telemetry found for {mpu_status.label}')

        new_telementry = odometer.status_update_telemetry(mpu_status, existing_telemetry)

        # the heading is the heading of motion, as updated by the status
        odometer.route_update(self.__route_to_next(odometer.current_block_label, odometer.heading))

        new_telementry = self.__block_crossing(odometer, new_telementry)

        self.__save_and_publish_changes(existing_telemetry, new_telementry)


    def __handle_TurnoutStatus(self, turnout_status: TurnoutStatus) -> None:
        self.logger.info(f'handle_TurnoutStatus:{turnout_status}')
        self.update_turnout(turnout_status)


    def __handle_TrackReport(self, track_report: TrackReport) -> None:
        self.logger.info(f'handle_TrackReport:{track_report}')

        if not track_report.mode.is_no_power():
            return

        # MPUs stop when the track power goes off
        for odometer in self.__odometers.values():
            if odometer.model_ms_speed == 0.0:
                continue

            existing_telemetry = PersistentMPUTelemetry.find(odometer.mpu.label)
            if existing_telemetry is None:
                self.logger.warning(f'no existing telemetry found for {odometer.mpu.label}')
                continue

            new_telementry = odometer.power_off_telemetry(existing_telemetry)
            new_telementry = self.__block_crossing(odometer, new_telementry)

            self.__save_and_publish_changes(existing_telemetry, new_telementry)

        # MPUs without odometers
        PersistentMPUTelemetry.zero_speeds()


    # ----------------------------------------------------------------------------------------------------------------

    def __block_crossing(self, odometer: Odometer,
                         existing_telemetry: PersistentMPUTelemetry) -> PersistentMPUTelemetry:
        """
        if the centre of the MPU has crossed into the next block, the telemetry is moved to the next block - but only
        if the leading pickup of the MPU has already been reported in the next block, so that detectors correct the
        odometer in normal running
        """
        if not odometer.has_crossed_boundary(existing_telemetry):
            return existing_telemetry

        next_block_label = odometer.next_block_label

        if odometer.mpu.address not in self.__occupants.get(next_block_label, set()):
            return existing_telemetry

        route = self.__route_to_next(next_block_label, odometer.heading)
        new_telemetry = odometer.block_crossing_telemetry(existing_telemetry, route)

        self.logger.info(f'{odometer.mpu.label} centreline in {next_block_label}')

        return new_telemetry


    def __route_to_next(self, block_label: str, heading: Heading) -> RouteToNext | None:
        if not heading.is_assigned():
            self.logger.warning(f'cannot determine oute to next with heading {heading.name}')
            return None

        routes = self.planner.routes_to_next_block(block_label, heading, *self.turnouts)

        if not routes:
            self.logger.warning(f'no route from block {block_label} with heading {heading.name} - '
                                f'a turnout is set against the MPU')
            return None

        return routes[0]


    def __save_and_publish_changes(self, existing_telemetry: PersistentMPUTelemetry,
                                   new_telemetry: PersistentMPUTelemetry) -> None:
        """
        the telemetry is saved and published only if it has changed
        """
        if new_telemetry == existing_telemetry:
            return

        new_telemetry.save()
        self.publish_update_message(new_telemetry)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def turnouts(self) -> list[TurnoutStatus]:
        return list(self.__turnouts.values())


    def update_turnout(self, turnout: TurnoutStatus) -> None:
        self.__turnouts[turnout.label] = turnout


    def get_occupants(self, block_label: str) -> set[int]:
        return self.__occupants.get(block_label, set())


    def update_occupants(self, block_status: BlockStatus) -> None:
        self.__occupants[block_status.label] = {occupant.mpu_address for occupant in block_status.occupants}


    def get_orientation(self, mpu_addr: int) -> Orientation:
        try:
            return self.__orientations[mpu_addr]
        except KeyError:
            return Orientation.UNKNOWN


    def set_orientation(self, mpu_addr: int, orientation: Orientation) -> None:
        self.__orientations[mpu_addr] = orientation


    def get_odometer(self, mpu_addr: int) -> Odometer:
        return self.__odometers[mpu_addr]  # may raise KeyError


    def initialise_odometer(self, telemetry: MPUTelemetry) -> None:
        mpu_status = PersistentMPUStatus.find(telemetry.mpu_label)

        if not mpu_status:
            self.logger.warning(f'could not find MPU status for label {telemetry.mpu_label}')
            raise KeyError(telemetry.mpu_label)

        mpu = self.inventory.mpu(telemetry.mpu_label)

        if not mpu:
            self.logger.warning(f'could not find MPU for label {telemetry.mpu_label}')
            raise KeyError(telemetry.mpu_label)

        orientation = self.get_orientation(mpu_status.mpu_address)
        self.__odometers[mpu_status.mpu_address] = Odometer.construct(mpu, telemetry.block_label, orientation)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def conf(self):
        return self.__conf


    @property
    def planner(self):
        return self.__planner


    @property
    def inventory(self):
        return self.__inventory


    @property
    def publish_update_message(self):
        return self.__publish_update_message


    @property
    def logger(self):
        return self.__logger


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        turnouts = '{' + ', '.join(f'{key}:{value.position.name}' for key, value in self.__turnouts.items()) + '}'
        orientations = '{' + ', '.join(f'{key}:{value.name}' for key, value in self.__orientations.items()) + '}'
        occupants = '{' + ', '.join(f'{key}:{value}' for key, value in self.__occupants.items()) + '}'
        odometers = '{' + ', '.join(f'{key}:{value}' for key, value in self.__odometers.items()) + '}'

        return (
            f'TelemetryHandler:{{conf:{self.conf}, turnouts:{turnouts}, orientations:{orientations}, '
            f'occupants:{occupants}, odometers:{odometers}}}')
