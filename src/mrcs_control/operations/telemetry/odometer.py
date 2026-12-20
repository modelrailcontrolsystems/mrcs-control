"""
Created on 6 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A running distance measumement
"""

import statistics
import time
from typing import Any, Self


# --------------------------------------------------------------------------------------------------------------------

class Odometer(object):
    """
    a running distance measumement
    """


    @classmethod
    def start(cls, mpu_label: str, current_block_label: str, next_block_label: str) -> Self:
        return cls(mpu_label, current_block_label, next_block_label, 0.0, 0.0, time.time())


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, mpu_label: str, current_block_label: str, next_block_label: str, model_ms_speed: float,
                 distance: float, rec_time: float):
        self.__mpu_label = mpu_label
        self.__current_block_label = current_block_label
        self.__next_block_label = next_block_label
        self.__model_ms_speed = model_ms_speed  # metres per second
        self.__distance = distance  # metres
        self.__rec_time = rec_time  # timestamp


    def __eq__(self, other: Any) -> bool:
        try:
            return (self.mpu_label == other.mpu_label and self.current_block_label == other.current_block_label and
                    self.next_block_label == other.next_block_label and self.model_ms_speed == other.model_ms_speed and
                    self.distance == other.distance and self.rec_time == other.rec_time)
        except (AttributeError, TypeError):
            return False


    def __lt__(self, other):
        return self.mpu_label < other.mpu_label


    # ----------------------------------------------------------------------------------------------------------------

    def update_speed(self, model_ms_speed: float, test_now: float | None = None) -> None:
        average_model_ms_speed = statistics.mean([self.model_ms_speed, model_ms_speed])

        now = time.time() if test_now is None else test_now
        elapsed_time = now - self.rec_time

        distance = average_model_ms_speed * elapsed_time

        self.__model_ms_speed = round(model_ms_speed, 3)
        self.__distance = round(self.distance + distance, 3)
        self.__rec_time = round(now, 3)


    def shift_blocks(self, next_block_label: str) -> None:
        self.__current_block_label = self.next_block_label
        self.__next_block_label = next_block_label


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def mpu_label(self):
        return self.__mpu_label


    @property
    def current_block_label(self):
        return self.__current_block_label


    @property
    def next_block_label(self):
        return self.__next_block_label


    @property
    def model_ms_speed(self):
        return self.__model_ms_speed


    @property
    def distance(self):
        return self.__distance


    @property
    def rec_time(self):
        return self.__rec_time


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'Odometer:{{mpu_label:{self.mpu_label}, current_block_label:{self.current_block_label}, '
                f'next_block_label:{self.next_block_label}, model_ms_speed:{self.model_ms_speed}, '
                f'distance:{round(self.distance, 3)}, rec_time:{self.rec_time}}}')
