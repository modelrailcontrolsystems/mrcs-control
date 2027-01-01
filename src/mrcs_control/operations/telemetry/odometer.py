"""
Created on 6 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A running distance measumement

Block offsets are the position of the centre point of the MPU, in metres from the down end of the block.
Distance travelled is added going UP, and subtracted going DOWN.

The odometer is the source of truth. Journeys start and end stationary, so errors from the lag of the reported speed
behind the actual speed cancel out over a journey. A detector correction made at speed would lock in that lag error,
so the odometer is corrected by a detector only at low speed - where positional accuracy matters, and the error is
small. Typically, the leading pickup of the MPU is detected in the next block before the centre point of the MPU has
entered the block. The block label is not updated until the centre point has entered the block, as estimated by the
odometer.

The direction reported by the Odometer is the direction of motion. The direction reported by MPUStatus is the throttle
position. Thus the direction reported by the Odometer only changes when the MPU passes through zero speed.

Distance is found from the average of the previous and latest speeds, except when the MPU was stationary - in this
case, it is taken that the MPU started moving at the time of the latest status, so no distance has been travelled.
This includes the case of restoration of track power.
"""

import statistics
import time
from typing import Any, Self

from mrcs_control.equipment.motive_power_unit.persistent_mpu_telemetry import PersistentMPUTelemetry
from mrcs_core.data.datum import Datum
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.inventory.motive_power_unit.mpu import MPU
from mrcs_core.layout.route.route_to_next import RouteToNext
from mrcs_core.navigation.navigation import Direction, Heading, Orientation


# --------------------------------------------------------------------------------------------------------------------

class Odometer(object):
    """
    a running distance measumement
    """


    @classmethod
    def construct(cls, mpu: MPU, current_block_label: str, orientation: Orientation) -> Self:
        now = time.time()
        return cls(mpu, current_block_label, None, None, orientation, Direction.UNKNOWN, 0.0, 0.0, now)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, mpu: MPU, current_block_label: str, current_block_length: float | None,
                 next_block_label: str | None, orientation: Orientation, direction: Direction,
                 model_ms_speed: float, distance: float, rec_time: float):
        self.__mpu = mpu
        self.__current_block_label = current_block_label
        self.__current_block_length = current_block_length  # metres
        self.__next_block_label = next_block_label
        self.__orientation = orientation
        self.__direction = direction  # direction of motion
        self.__model_ms_speed = model_ms_speed  # metres per second
        self.__distance = distance  # metres
        self.__rec_time = round(rec_time, 3)  # timestamp


    def __eq__(self, other: Any) -> bool:
        try:
            return (self.mpu == other.mpu and self.current_block_label == other.current_block_label and
                    self.current_block_length == other.current_block_length and
                    self.next_block_label == other.next_block_label and self.orientation == other.orientation and
                    self.direction == other.direction and self.model_ms_speed == other.model_ms_speed and
                    self.distance == other.distance and self.rec_time == other.rec_time)
        except (AttributeError, TypeError):
            return False


    def __lt__(self, other: Any) -> bool:
        return self.mpu.label < other.mpu.label


    # ----------------------------------------------------------------------------------------------------------------

    def status_update_telemetry(self, mpu_status: MPUStatus, telemetry: PersistentMPUTelemetry,
                                test_now: float | None = None) -> PersistentMPUTelemetry:
        self.status_update(mpu_status, test_now=test_now)
        return self.__distance_telemetry(telemetry)


    def timed_update_telemetry(self, telemetry: PersistentMPUTelemetry,
                               test_now: float | None = None) -> PersistentMPUTelemetry:
        self.timed_update(test_now=test_now)
        return self.__distance_telemetry(telemetry)


    def power_off_telemetry(self, telemetry: PersistentMPUTelemetry,
                            test_now: float | None = None) -> PersistentMPUTelemetry:
        self.power_off(test_now=test_now)
        return self.__distance_telemetry(telemetry)


    def correction_on_detection(self, telemetry: PersistentMPUTelemetry,
                                test_now: float | None = None) -> PersistentMPUTelemetry:
        """
        The leading pickup of the MPU has been detected in the next block - the offset is corrected to the
        transit point. If the transit point is unknown, the odometer is not corrected.
        """
        transit_position = self.transit_position()

        if transit_position is None:
            return self.timed_update_telemetry(telemetry, test_now=test_now)

        self.__distance = 0.0
        self.rec_time = time.time() if test_now is None else test_now

        return PersistentMPUTelemetry(self.mpu.label, self.current_block_label, Datum.round(transit_position),
                                      self.world_kph_speed, self.heading)


    def block_crossing_telemetry(self, telemetry: PersistentMPUTelemetry,
                                 route: RouteToNext | None) -> PersistentMPUTelemetry:
        """
        The centre of the MPU has crossed into the next block - route is the route from the next block, or None.
        The offset is converted to the next block - going DOWN, this needs the length of the next block.
        """
        if self.next_block_label is None:
            raise RuntimeError('cannot cross into the next block when the next block is None')

        if self.heading == Heading.DOWN:
            next_block_length = self.__route_length(route) or 0.0  # None if the exit is blocked
            block_offset = Datum.round(telemetry.block_offset + next_block_length)
        else:
            current_block_length = self.current_block_length or 0.0
            block_offset = Datum.round(telemetry.block_offset - current_block_length)

        self.__current_block_label = self.next_block_label
        self.route_update(route)

        return PersistentMPUTelemetry(self.mpu.label, self.current_block_label, block_offset, self.world_kph_speed,
                                      self.heading)


    # ----------------------------------------------------------------------------------------------------------------

    def status_update(self, mpu_status: MPUStatus, test_now: float | None = None) -> None:
        is_stationary = self.model_ms_speed == 0.0

        # direction - the throttle direction takes effect only when the MPU passes through zero speed
        if is_stationary:
            self.__direction = mpu_status.direction

        # distance - a stationary MPU starts moving at the time of the latest status
        latest_model_ms_speed = self.mpu.model_ms_speed(mpu_status.world_kph_speed)
        average_model_ms_speed = statistics.mean([self.model_ms_speed, latest_model_ms_speed])

        now = time.time() if test_now is None else test_now
        elapsed_time = now - self.rec_time

        distance = 0.0 if is_stationary else average_model_ms_speed * elapsed_time

        self.__model_ms_speed = latest_model_ms_speed
        self.__distance = self.distance + distance  # unrounded - see __distance_telemetry
        self.rec_time = now


    def is_slow_moving(self, speed_limit: float) -> bool:
        """
        speed_limit is a world speed in kph - detector corrections are made only when the MPU is slow moving
        """
        return 0.0 < self.world_kph_speed <= speed_limit


    def is_plausible_transit(self, telemetry: PersistentMPUTelemetry | None, tolerance: float,
                             test_now: float | None = None) -> bool:
        """
        A block transit is plausible if the estimated position of the MPU is within tolerance (metres) of the point
        at which it would be detected in the next block - if the position is unknown, the transit is not plausible
        """
        discrepancy = self.transit_discrepancy(telemetry, test_now=test_now)

        return discrepancy is not None and abs(discrepancy) <= tolerance


    def transit_discrepancy(self, telemetry: PersistentMPUTelemetry | None,
                            test_now: float | None = None) -> float | None:
        """
        the distance in metres by which the estimated position of the MPU is ahead of the point at which it would be
        detected in the next block, in the direction of travel, or None if this is unknown - positive if the odometer
        has over-counted, negative if it has under-counted
        the leading pickup of the MPU is detected first, so its centre is short of the boundary by its detection offset
        """
        if telemetry is None or telemetry.block_label != self.current_block_label:
            return None

        transit_position = self.transit_position()

        if transit_position is None:
            return None

        # estimated position - the stored offset, plus the distance travelled at the current speed
        now = time.time() if test_now is None else test_now
        distance = self.model_ms_speed * (now - self.rec_time)
        sign = -1.0 if self.heading == Heading.DOWN else 1.0

        position = telemetry.block_offset + sign * distance

        return Datum.round(sign * (position - transit_position))


    def transit_position(self) -> float | None:
        """
        the offset of the centre of the MPU when its leading pickup is detected in the next block, or None if unknown
        """
        if not self.heading.is_assigned():
            return None

        detection_offset = self.mpu.detection_offset(self.direction) / 1000.0

        if self.heading == Heading.DOWN:
            return -detection_offset

        if self.current_block_length is None:
            return None

        # noinspection PyTypeChecker
        return self.current_block_length + detection_offset


    def has_crossed_boundary(self, telemetry: PersistentMPUTelemetry) -> bool:
        """
        the centre of the MPU has crossed the boundary of the next block, as estimated by the odometer
        """
        if self.next_block_label is None:
            return False

        if self.heading == Heading.DOWN:
            return telemetry.block_offset < 0.0

        if self.heading == Heading.UP and self.current_block_length is not None:
            return telemetry.block_offset > self.current_block_length

        return False


    def is_report_due(self, reporting_interval: float, test_now: float | None = None) -> bool:
        """
        reporting_interval is in seconds - a report is due if the MPU is moving and has not reported for the interval
        """
        now = time.time() if test_now is None else test_now
        return self.model_ms_speed > 0.0 and now - self.rec_time >= reporting_interval


    def timed_update(self, test_now: float | None = None) -> None:
        """
        there has been no status since the last update, so the MPU has travelled at constant speed
        """
        now = time.time() if test_now is None else test_now
        elapsed_time = now - self.rec_time

        distance = self.model_ms_speed * elapsed_time

        self.__distance = self.distance + distance  # unrounded - see __distance_telemetry
        self.rec_time = now


    def power_off(self, test_now: float | None = None) -> None:
        """
        the MPU stops when the track power goes off - it travels at its current speed until then
        """
        now = time.time() if test_now is None else test_now
        elapsed_time = now - self.rec_time

        distance = self.model_ms_speed * elapsed_time

        self.__model_ms_speed = 0.0
        self.__distance = self.distance + distance  # unrounded - see __distance_telemetry
        self.rec_time = now


    def route_update(self, route: RouteToNext | None) -> None:
        """
        route is the route from the current block, or None if there is no route
        """
        self.__next_block_label = self.__route_next_block_label(route)
        self.__current_block_length = self.__route_length(route)


    # ----------------------------------------------------------------------------------------------------------------

    def __distance_telemetry(self, telemetry: PersistentMPUTelemetry) -> PersistentMPUTelemetry:
        # telemetry - the distance travelled is added going UP, and subtracted going DOWN
        sign = -1.0 if self.heading == Heading.DOWN else 1.0
        block_offset = Datum.round(telemetry.block_offset + sign * self.distance)

        # carry forward the distance lost to rounding, so that short intervals at low speeds are not lost
        applied_distance = sign * (block_offset - telemetry.block_offset)
        self.__distance = round(self.distance - applied_distance, 6)  # remove float noise only

        return PersistentMPUTelemetry(self.mpu.label, self.current_block_label, block_offset, self.world_kph_speed,
                                      self.heading)


    @staticmethod
    def __route_next_block_label(route: RouteToNext | None) -> str | None:
        if route is None or route.next_location is None:
            return None

        return route.next_location.block_label


    @staticmethod
    def __route_length(route: RouteToNext | None) -> float | None:
        return None if route is None else round(route.length / 1000.0, 3)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def mpu(self):
        return self.__mpu


    @property
    def current_block_label(self):
        return self.__current_block_label


    @property
    def current_block_length(self) -> float | None:
        return self.__current_block_length


    @property
    def next_block_label(self):
        return self.__next_block_label


    @property
    def orientation(self):
        return self.__orientation


    @orientation.setter
    def orientation(self, orientation: Orientation):
        self.__orientation = orientation


    @property
    def direction(self):
        return self.__direction


    @property
    def heading(self) -> Heading:
        if not self.orientation.is_known() or not self.direction.is_known():
            return Heading.UNASSIGNED

        return Heading.for_orientation_direction(self.orientation, self.direction)


    @property
    def model_ms_speed(self):
        return self.__model_ms_speed


    @property
    def world_kph_speed(self) -> float:
        return self.mpu.scale.world_kph_speed(self.model_ms_speed)


    @property
    def distance(self):
        return self.__distance


    @property
    def rec_time(self):
        return self.__rec_time


    @rec_time.setter
    def rec_time(self, rec_time: float):
        self.__rec_time = round(rec_time, 3)


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'Odometer:{{mpu:{self.mpu.label}, current_block_label:{self.current_block_label}, '
                f'current_block_length:{self.current_block_length}, next_block_label:{self.next_block_label}, '
                f'orientation:{self.orientation}, direction:{self.direction}, model_ms_speed:{self.model_ms_speed}, '
                f'distance:{round(self.distance, 3)}, rec_time:{self.rec_time}}}')
