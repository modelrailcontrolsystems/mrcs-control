"""
Created on 28 Nov 2026

@author: Bruno Beloff (bbeloff@me.com)

A register of the most recently sent MPUStatus reports, intended to prevent duplicate reports from being published.
"""

from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus


# TODO: MPUStatusFilter is a candidate for generics
# --------------------------------------------------------------------------------------------------------------------

class MPUStatusFilter(object):
    """
    a register of the most recently sent MPUStatus reports
    """


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self):
        self.__statuses: dict[str, MPUStatus] = {}


    # ----------------------------------------------------------------------------------------------------------------

    def has_changed(self, status: MPUStatus) -> bool:
        if (status.label not in self.statuses) or (status != self.statuses[status.label]):
            self.statuses[status.label] = status
            return True

        return False


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def statuses(self):
        return self.__statuses


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        statuses = '{' + ', '.join(f'{label}: {status}' for label, status in self.statuses.items()) + '}'
        return f'MPUStatusFilter:{{statuses:{statuses}}}'
