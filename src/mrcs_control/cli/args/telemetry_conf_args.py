"""
Created on 30 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

https://realpython.com/command-line-interfaces-python-argparse/
"""

from mrcs_core.cli.args.common_args import CommonArgs
from mrcs_core.operations.telemetry.telemetry_conf import TelemetryConf


# --------------------------------------------------------------------------------------------------------------------

class TelemetryConfArgs(CommonArgs):
    """unix command line handler"""


    def __init__(self, description):
        super().__init__(description)

        self._parser.add_argument('-sd', '--set-detection-speed-limit', action='store', type=float,
                                  help=f'set detection speed limit (default '
                                       f'{TelemetryConf.DEFAULT_DETECTION_SPEED_LIMIT} Kph)')

        self._parser.add_argument('-st', '--set-transit-tolerance', action='store', type=float,
                                  help=f'set transit tolerance (default '
                                       f'{TelemetryConf.DEFAULT_TRANSIT_TOLLERANCE} m)')

        self._parser.add_argument('-sc', '--set-perform-corrections', action='store', type=int,
                                  help=f'set perform corrections (default '
                                       f'{TelemetryConf.DEFAULT_PERFORM_CORRECTIONS})')

        self._parser.add_argument('-sr', '--set-reporting-interval', action='store', type=int,
                                  help=f'set reporting interval (default '
                                       f'{TelemetryConf.DEFAULT_REPORTING_INTERVAL})')

        self._parser.add_argument('-d', '--set-defaults', action='store_true', help='restore factory settings')

        self._args = self._parser.parse_args()


    # ----------------------------------------------------------------------------------------------------------------

    def is_update(self) -> bool:
        return (self.set_detection_speed_limit or self.set_transit_tolerance or self.set_perform_corrections or
                self.set_reporting_interval)


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def set_detection_speed_limit(self) -> bool:
        return self._args.set_detection_speed_limit is not None


    @property
    def detection_speed_limit(self):
        return self._args.set_detection_speed_limit


    @property
    def set_transit_tolerance(self) -> bool:
        return self._args.set_transit_tolerance is not None


    @property
    def transit_tolerance(self):
        return self._args.set_transit_tolerance


    @property
    def set_perform_corrections(self) -> bool:
        return self._args.set_perform_corrections is not None


    @property
    def perform_corrections(self):
        return self._args.set_perform_corrections == 1


    @property
    def set_reporting_interval(self) -> bool:
        return self._args.set_reporting_interval is not None


    @property
    def reporting_interval(self):
        return self._args.set_reporting_interval


    @property
    def set_defaults(self):
        return self._args.set_defaults


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'TelemetryConfArgs:{{set_detection_speed_limit:{self.set_detection_speed_limit}, '
                f'set_transit_tolerance:{self.set_transit_tolerance}, '
                f'set_perform_corrections:{self.set_perform_corrections}, '
                f'set_reporting_interval:{self.set_reporting_interval}, set_defaults:{self.set_defaults}, '
                f'indent:{self.indent}, verbose:{self.verbose}}}')
