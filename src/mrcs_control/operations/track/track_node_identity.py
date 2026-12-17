"""
Created on 5 Sep 2026

@author: Bruno Beloff (bbeloff@me.com)

An enumeration of all the track node serial numbers
"""

from enum import IntEnum, unique

from mrcs_core.data.meta_enum import MetaEnum


# --------------------------------------------------------------------------------------------------------------------

@unique
class TrackNodeSerial(IntEnum, metaclass=MetaEnum):
    """
    An enumeration of all the track node serial numbers
    """

    NODE = 1
    TRACK_STATUS = 2
    ALERT = 3


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return f'{self.name}{{{self.value}}}'
