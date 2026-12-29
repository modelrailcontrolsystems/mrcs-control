"""
Created on 18 Dec 2026

@author: Bruno Beloff (bbeloff@me.com)

https://realpython.com/command-line-interfaces-python-argparse/
"""

from mrcs_core.cli.args.multimode_args import MultimodeArgs
from mrcs_core.operations.alert.alert_command import AlertCommand
from mrcs_core.operations.telemetry.telemetry_command import TelemetryCommand


# --------------------------------------------------------------------------------------------------------------------

class TelemetryClientArgs(MultimodeArgs):
    """unix command line handler"""


    def __init__(self, description):
        super().__init__(description)

        self._parser.add_argument('-m', '--monitor', action='store_true', help='monitor messages')

        group = self._parser.add_mutually_exclusive_group(required=False)
        group.add_argument('-p', '--place', action='store', type=str, nargs=3, metavar=('MPU', 'BLOCK', 'OFFSET'),
                           help='position the MPU')
        group.add_argument('-l', '--list', action='store_true', help='list all MPUs')

        self._args = self._parser.parse_args()


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def has_command(self) -> bool:
        return self.place is not None or self.list


    @property
    def command(self) -> AlertCommand:
        if self.place is not None:
            return TelemetryCommand.construct_PLACE(self.place[0], self.place[1], float(self.place[2]))

        if self.list:
            return TelemetryCommand.construct_LIST_ALL()

        raise ValueError('no command has been selected')


    # ----------------------------------------------------------------------------------------------------------------


    @property
    def monitor(self):
        return self._args.monitor


    @property
    def place(self):
        return self._args.place


    @property
    def list(self):
        return self._args.list


    @property
    def delete(self):
        return self._args.delete


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return (f'TelemetryClientArgs:{{test:{self.test}, monitor:{self.monitor}, place:{self.place}, '
                f'list:{self.list}, indent:{self.indent}, verbose:{self.verbose}}}')
