"""
Created on 6 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

A running distance measumement
"""

import statistics
from typing import Any, Self

from mrcs_core.data.iso_datetime import ISODatetime
from mrcs_core.data.scale import Conv


# --------------------------------------------------------------------------------------------------------------------

class Odometer(object):
    """
    a running distance measumement
    """


    @classmethod
    def start(cls, mpu_label: str, current_block_label: str, next_block_label: str) -> Self:
        return cls(mpu_label, current_block_label, next_block_label, 0.0, 0.0, ISODatetime.now())


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, mpu_label: str, current_block_label: str, next_block_label: str, speed: float, distance: float,
                 rec_time: ISODatetime):
        self.__mpu_label = mpu_label
        self.__current_block_label = current_block_label
        self.__next_block_label = next_block_label
        self.__speed = speed  # metres per second
        self.__distance = distance  # metres
        self.__rec_time = rec_time  # ISO datetime


    def __eq__(self, other: Any) -> bool:
        try:
            return (self.mpu_label == other.mpu_label and self.current_block_label == other.current_block_label and
                    self.next_block_label == other.next_block_label and self.speed == other.speed and
                    self.distance == other.distance and self.rec_time == other.rec_time)
        except (AttributeError, TypeError):
            return False


    # ----------------------------------------------------------------------------------------------------------------

    def update_speed(self, kph_speed: float, test_now: ISODatetime | None = None) -> None:
        new_speed = Conv.ms(kph_speed)
        average_speed = statistics.mean([self.speed, new_speed])

        now = ISODatetime.now() if test_now is None else test_now
        elapsed_timedelta = now - self.rec_time
        elapsed_time = elapsed_timedelta.total_seconds()

        distance = average_speed * elapsed_time

        self.__speed = round(new_speed, 3)
        self.__distance += round(distance, 3)
        self.__rec_time = now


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
    def speed(self):
        return self.__speed


    @property
    def distance(self):
        return self.__distance


    @property
    def rec_time(self):
        return self.__rec_time


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'Odometer:{{mpu_label:{self.mpu_label}, current_block_label:{self.current_block_label}, '
                f'next_block_label:{self.next_block_label}, speed:{self.speed}, distance:{self.distance}, '
                f'rec_time:{self.rec_time}}}')
