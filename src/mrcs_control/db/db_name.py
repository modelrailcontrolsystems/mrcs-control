"""
Created on 2 Jan 2026

@author: Bruno Beloff (bbeloff@me.com)

SQLite databases used by mrcs_control
"""

from enum import StrEnum


# --------------------------------------------------------------------------------------------------------------------

class DbName(StrEnum):
    """
    SQLite databases used by mrcs_control
    """

    Admin = 'Admin'  # users
    Alert = 'Alert'  # alerts
    Cron = 'Cron'  # cron and crontab
    MessageLog = 'MessageLog'  # message recorder
    MPU = 'MPU'  # motive power units
    Telemetry = 'Telemetry'  # motive power units
    Test = 'Test'  # used by unit tests
    Track = 'Track'  # BlockStatus
    Turnout = 'Turnout'  # TurnoutStatus
