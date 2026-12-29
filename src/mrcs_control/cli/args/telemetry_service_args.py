"""
Created on 17 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

https://realpython.com/command-line-interfaces-python-argparse/
"""

from mrcs_control.cli.args.subscriber_control_args import SubscriberControlArgs
from mrcs_control.operations.telemetry.telemetry_node import TelemetryNode


# --------------------------------------------------------------------------------------------------------------------

class TelemetryServiceArgs(SubscriberControlArgs):
    """unix command line handler"""


    def __init__(self, description):
        super().__init__(description)

        interval = TelemetryNode.DEFAULT_REPORTING_INTERVAL

        self._parser.add_argument('-c', '--clean', action='store_true', help='clean database')

        group = self._parser.add_mutually_exclusive_group(required=True)
        group.add_argument('-l', '--list', action='store_true', help='list MPU telemetry status')
        group.add_argument('-r', '--run', action='store_true', help='run the monitor')

        self._parser.add_argument('-n', '--reporting-interval', action='store', type=int, default=interval,
                                  help=f'reporting interval (default {interval})')

        self._args = self._parser.parse_args()


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def clean(self):
        return self._args.clean


    @property
    def list(self):
        return self._args.list


    @property
    def run(self):
        return self._args.run


    @property
    def reporting_interval(self):
        return self._args.reporting_interval


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'TelemetryServiceArgs:{{test:{self.test}, clean:{self.clean}, drain:{self.drain}, '
                f'list:{self.list}, run:{self.run}, reporting_interval:{self.reporting_interval}, '
                f'indent:{self.indent}, verbose:{self.verbose}}}')
