"""
Created on 31 Oct 2026

@author: Bruno Beloff (bbeloff@me.com)

The augmented states of a single speed trial journey
"""

from enum import StrEnum, unique

from mrcs_core.equipment.motive_power_unit.mpu_enums import MPUDirection
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.operations.speed.speed_log import SpeedLog
from mrcs_core.operations.state_machine import StateMachine


# --------------------------------------------------------------------------------------------------------------------

@unique
class Node(StrEnum):
    """
    the state machine nodes a single speed trial journey
    """

    STANDBY = 'STANDBY'
    STARTING = 'STARTING'
    TRIAL_RUNNING = 'TRIAL_RUNNING'
    TRIAL_ENDED = 'TRIAL_ENDED'
    STOPPING = 'STOPPING'
    STOPPED = 'STOPPED'


# --------------------------------------------------------------------------------------------------------------------

class SpeedTrialState(StateMachine[Node]):
    """
    the augmented states of a single speed trial journey
    """

    __TRANSITIONS = {
        Node.STANDBY: {Node.STARTING},
        Node.STARTING: {Node.TRIAL_RUNNING},
        Node.TRIAL_RUNNING: {Node.TRIAL_ENDED},
        Node.TRIAL_ENDED: {Node.STOPPING},
        Node.STOPPING: {Node.STOPPED},
        Node.STOPPED: {Node.STANDBY, Node.STARTING}
    }


    @classmethod
    def transitions(cls) -> dict[Node, set[Node]]:
        return cls.__TRANSITIONS


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, direction: MPUDirection = MPUDirection.UNKNOWN, latest_mpu_status: MPUStatus | None = None,
                 speed_log: SpeedLog | None = None):
        super().__init__(Node.STANDBY)

        self.__direction = direction
        self.__latest_mpu_status = latest_mpu_status
        self.__speed_log = speed_log


    # ----------------------------------------------------------------------------------------------------------------

    def is_STARTING(self) -> bool:
        return self._is(Node.STARTING)


    def is_TRIAL_RUNNING(self) -> bool:
        return self._is(Node.TRIAL_RUNNING)


    def is_TRIAL_ENDED(self) -> bool:
        return self._is(Node.TRIAL_ENDED)


    def is_STOPPING(self) -> bool:
        return self._is(Node.STOPPING)


    def is_STOPPED(self) -> bool:
        return self._is(Node.STOPPED)


    # ----------------------------------------------------------------------------------------------------------------

    def go_STARTING(self, direction: MPUDirection) -> None:
        self._go(Node.STARTING)
        self.__direction = direction
        self.__latest_mpu_status = None
        self.__speed_log = None


    def go_TRIAL_RUNNING(self) -> None:
        self.__speed_log = SpeedLog.start(self.latest_mpu_status)
        self._go(Node.TRIAL_RUNNING)


    def mark(self) -> None:
        if not self._is(Node.TRIAL_RUNNING):
            raise RuntimeError(f'Mark only permitted when TRIAL_RUNNING.')

        self.speed_log.mark(self.latest_mpu_status)


    def go_TRIAL_ENDED(self) -> None:
        self._go(Node.TRIAL_ENDED)


    def go_STOPPING(self) -> None:
        self._go(Node.STOPPING)
        self.speed_log.mark(self.latest_mpu_status)


    def go_STOPPED(self) -> None:
        self._go(Node.STOPPED)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def direction(self):
        return self.__direction


    @property
    def latest_mpu_status(self) -> MPUStatus:
        latest_mpu_status = self.__latest_mpu_status
        if latest_mpu_status is None:
            raise ValueError('There is no latest MPUStatus.')

        return latest_mpu_status


    @latest_mpu_status.setter
    def latest_mpu_status(self, latest_mpu_status: MPUStatus):
        self.__latest_mpu_status = latest_mpu_status


    @property
    def speed_log(self) -> SpeedLog:
        speed_log = self.__speed_log
        if speed_log is None:
            raise RuntimeError('Cannot report speed_log None.')

        return speed_log


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        speed_logs = None if self.__speed_log is None else len(self.__speed_log)
        return (f'SpeedTrialState:{{node:{self.node}, direction:{self.direction}, '
                f'latest_mpu_status:{self.__latest_mpu_status}, speed_logs:{speed_logs}}}')
