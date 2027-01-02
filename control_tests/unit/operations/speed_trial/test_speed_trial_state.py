"""
Created on 10 Nov 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/speed/test_speed_trial_state.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.speed_trial.speed_trial_state import Node, SpeedTrialState
from mrcs_core.equipment.motive_power_unit.mpu_functions import MPUFunctions
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.navigation.navigation import Direction
from mrcs_core.operations.state_machine import StateMachineException
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestSpeedTrialState(MRCSTestCase):

    @staticmethod
    def __mpu_status(reported_speed: int):
        return MPUStatus('A', 1, MPUFunctions([]), 10, reported_speed, 0.0,
                         Direction.FORWARD, 1234.5678)


    @classmethod
    def __running_state(cls, reported_speed: int) -> SpeedTrialState:
        state = SpeedTrialState()
        state.go_STARTING(Direction.FORWARD)
        state.latest_mpu_status = cls.__mpu_status(reported_speed)
        state.go_TRIAL_RUNNING()

        return state


    @classmethod
    def __stopped_state(cls) -> SpeedTrialState:
        state = cls.__running_state(20)
        state.go_TRIAL_ENDED()
        state.go_STOPPING()
        state.go_STOPPED()

        return state


    # ----------------------------------------------------------------------------------------------------------------

    def test_construct(self):
        obj1 = SpeedTrialState()
        self.assertEqual(Node.STANDBY, obj1.node)
        self.assertEqual(Direction.UNKNOWN, obj1.direction)


    def test_construct_with_speed(self):
        obj1 = SpeedTrialState(direction=Direction.FORWARD, latest_mpu_status=self.__mpu_status(12))
        self.assertEqual(Direction.FORWARD, obj1.direction)
        self.assertEqual(12, obj1.latest_mpu_status.reported_speed)


    def test_latest_reported_speed_none(self):
        obj1 = SpeedTrialState()
        with self.assertRaises(ValueError):
            _ = obj1.latest_mpu_status


    def test_latest_reported_speed_set(self):
        obj1 = SpeedTrialState()
        obj1.latest_mpu_status = self.__mpu_status(30)
        self.assertEqual(30, obj1.latest_mpu_status.reported_speed)


    def test_speed_log_none(self):
        obj1 = SpeedTrialState()
        with self.assertRaises(RuntimeError):
            _ = obj1.speed_log


    # ----------------------------------------------------------------------------------------------------------------

    def test_transitions(self):
        self.assertEqual(set(Node), set(SpeedTrialState.transitions().keys()))


    def test_is_predicates(self):
        obj1 = SpeedTrialState()
        predicates = [obj1.is_STARTING, obj1.is_TRIAL_RUNNING, obj1.is_TRIAL_ENDED, obj1.is_STOPPING,
                      obj1.is_STOPPED]

        self.assertEqual([False] * 5, [predicate() for predicate in predicates])


    # ----------------------------------------------------------------------------------------------------------------

    def test_go_STARTING(self):
        obj1 = SpeedTrialState()
        obj1.go_STARTING(Direction.FORWARD)

        self.assertTrue(obj1.is_STARTING())
        self.assertEqual(Direction.FORWARD, obj1.direction)


    def test_go_STARTING_resets_speed(self):
        obj1 = SpeedTrialState(latest_mpu_status=self.__mpu_status(12))
        obj1.go_STARTING(Direction.FORWARD)

        with self.assertRaises(ValueError):
            _ = obj1.latest_mpu_status


    def test_go_TRIAL_RUNNING(self):
        obj1 = self.__running_state(20)

        self.assertTrue(obj1.is_TRIAL_RUNNING())
        self.assertEqual(1, len(obj1.speed_log))
        self.assertEqual(20, obj1.speed_log.reports[0].reported_speed)


    def test_mark(self):
        obj1 = self.__running_state(20)
        obj1.latest_mpu_status = self.__mpu_status(25)
        obj1.mark()

        self.assertEqual([20, 25], [report.reported_speed for report in obj1.speed_log.reports])


    def test_mark_not_running(self):
        obj1 = SpeedTrialState()
        with self.assertRaises(RuntimeError):
            obj1.mark()


    def test_go_TRIAL_ENDED(self):
        obj1 = self.__running_state(20)
        obj1.latest_mpu_status = self.__mpu_status(18)
        obj1.go_TRIAL_ENDED()

        self.assertTrue(obj1.is_TRIAL_ENDED())
        self.assertEqual([20, 18], [report.reported_speed for report in obj1.speed_log.reports])


    def test_mark_after_trial_ended(self):
        obj1 = self.__running_state(20)
        obj1.go_TRIAL_ENDED()

        with self.assertRaises(RuntimeError):
            obj1.mark()


    def test_go_STOPPING(self):
        obj1 = self.__running_state(20)
        obj1.go_TRIAL_ENDED()
        obj1.latest_mpu_status = self.__mpu_status(18)
        obj1.go_STOPPING()

        self.assertTrue(obj1.is_STOPPING())
        self.assertEqual([20, 20], [report.reported_speed for report in obj1.speed_log.reports])


    def test_go_STOPPED(self):
        obj1 = self.__stopped_state()
        self.assertTrue(obj1.is_STOPPED())


    def test_full_journey_speed_log(self):
        obj1 = self.__stopped_state()
        self.assertEqual(2, len(obj1.speed_log))


    # ----------------------------------------------------------------------------------------------------------------

    def test_restart_after_stopped(self):
        obj1 = self.__stopped_state()
        obj1.go_STARTING(Direction.FORWARD)

        self.assertTrue(obj1.is_STARTING())
        self.assertEqual(Direction.FORWARD, obj1.direction)

        with self.assertRaises(RuntimeError):
            _ = obj1.speed_log


    def test_go_TRIAL_RUNNING_from_STANDBY(self):
        obj1 = SpeedTrialState()
        obj1.latest_mpu_status = self.__mpu_status(20)

        with self.assertRaises(StateMachineException):
            obj1.go_TRIAL_RUNNING()


    def test_go_TRIAL_RUNNING_no_speed(self):
        obj1 = SpeedTrialState()
        obj1.go_STARTING(Direction.FORWARD)

        with self.assertRaises(ValueError):
            obj1.go_TRIAL_RUNNING()

        self.assertTrue(obj1.is_STARTING())


    def test_go_STOPPING_from_TRIAL_RUNNING(self):
        obj1 = self.__running_state(20)

        with self.assertRaises(StateMachineException):
            obj1.go_STOPPING()

        self.assertTrue(obj1.is_TRIAL_RUNNING())


    def test_go_STARTING_from_TRIAL_RUNNING(self):
        obj1 = self.__running_state(20)

        with self.assertRaises(StateMachineException):
            obj1.go_STARTING(Direction.FORWARD)

        self.assertEqual(Direction.FORWARD, obj1.direction)


    # ----------------------------------------------------------------------------------------------------------------

    def test_str(self):
        obj1 = SpeedTrialState(direction=Direction.FORWARD, latest_mpu_status=self.__mpu_status(20))
        self.assertEqual('SpeedTrialState:{node:STANDBY, direction:FORWARD{0}, latest_mpu_status:'
                         'MPUStatus:{label:A, mpu_address:1, functions:, throttle:10, reported_speed:20, '
                         'world_kph_speed:0.0, direction:FORWARD{0}, rec_time:1234.568}, speed_logs:None}',
                         str(obj1))


    def test_str_new(self):
        obj1 = SpeedTrialState()
        self.assertEqual('SpeedTrialState:{node:STANDBY, direction:UNKNOWN{2}, latest_mpu_status:None, '
                         'speed_logs:None}', str(obj1))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
