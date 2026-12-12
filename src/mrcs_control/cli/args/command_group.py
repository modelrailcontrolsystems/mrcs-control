"""
Created on 8 Oct 2026

@author: Bruno Beloff (bbeloff@me.com)

https://realpython.com/command-line-interfaces-python-argparse/
"""

from abc import ABC

from mrcs_control.cli.args.command_group_actions import CVAction, MPUDriveAction, TurnoutAction, Valid
from mrcs_control.dcc.z21.command.command import Command, XCommand
from mrcs_core.cli.args.common_args import CommonArgs
from mrcs_core.equipment.track.track_enums import TrackMode
from mrcs_core.equipment.turnout.turnout_enums import TurnoutPosition
from mrcs_core.navigation.navigation import Direction


# --------------------------------------------------------------------------------------------------------------------

class CommandGroup(CommonArgs, ABC):
    """unix command line handler"""


    def __init__(self, description):
        super().__init__(description)

        self._parser.add_argument('-m', '--monitor', action='store_true', help='monitor broadcast messages')

        group = self._parser.add_mutually_exclusive_group(required=False)
        group.add_argument('-rs', '--router-state', action='store_true', help='get control router state')
        group.add_argument('-tp', '--track-power', action='store', type=str, choices=['0', '1', '?'],
                           help='set or find track power')
        group.add_argument('-cd', '--can-detectors', action='store_true', help='get detector reports')
        group.add_argument('-st', '--set-turnout', action=TurnoutAction, nargs=2, metavar=('ADDR', 'POS'),
                           help='set turnout ADDR POS')
        group.add_argument('-gd', '--get-decoder', action='store', type=Valid.natural_number, metavar=('ADDR',),
                           help='get mpu decoder at ADDR')
        group.add_argument('-gm', '--get-mpu', action='store', type=Valid.natural_number, metavar=('ADDR',),
                           help='get mpu at ADDR')
        group.add_argument('-sm', '--set-mpu-drive', action=MPUDriveAction, nargs=3, metavar=('ADDR', 'DIR', 'SPEED'),
                           help='set mpu ADDR { FWD | REV } SPEED')
        group.add_argument('-rc', '--read-cv', action='store', type=Valid.natural_number, metavar=('ADDR',),
                           help='read CV at ADDR')
        group.add_argument('-wc', '--write-cv', action=CVAction, nargs=2, metavar=('ADDR', 'VALUE'),
                           help='write CV at ADDR to VALUE')


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def has_command(self) -> bool:
        return (self.router_state or self.track_power is not None or self.set_turnout is not None or
                self.can_detectors or self.get_decoder is not None or self.get_mpu is not None or
                self.set_mpu_drive is not None or self.read_cv is not None or self.write_cv is not None)


    @property
    def command(self) -> Command:
        if self.router_state:
            return Command.lan_system_get_data()

        if self.track_power is not None:
            if self.track_power == '0':
                mode = TrackMode.COMMAND_POWER_OFF
            elif self.track_power == '1':
                mode = TrackMode.COMMAND_POWER_ON
            else:
                mode = TrackMode.COMMAND_ENQUIRE

            return XCommand.lan_x_track_power(mode)

        if self.can_detectors:
            return Command.lan_can_detector()

        if self.set_turnout is not None:
            positon = TurnoutPosition.P0 if self.set_turnout[1] == 0 else TurnoutPosition.P1
            return XCommand.lan_x_set_turnout(self.set_turnout[0], positon)

        if self.get_decoder is not None:
            return Command.lan_railcom_get_data(self.get_decoder)

        if self.get_mpu is not None:
            return XCommand.lan_x_get_mpu(self.get_mpu)

        if self.set_mpu_drive is not None:
            direction = Direction.FORWARD if self.set_mpu_drive[1] == 'FWD' else Direction.REVERSE
            return XCommand.lan_x_set_mpu_drive(self.set_mpu_drive[0], direction, self.set_mpu_drive[2])

        if self.read_cv is not None:
            return XCommand.lan_x_get_cv(self.read_cv)

        if self.write_cv is not None:
            return XCommand.lan_x_set_cv(self.write_cv[0], self.write_cv[1])

        raise ValueError('no command has been selected')


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def monitor(self):
        return self._args.monitor


    @property
    def router_state(self):
        return self._args.router_state


    @property
    def track_power(self):
        return self._args.track_power


    @property
    def can_detectors(self):
        return self._args.can_detectors


    @property
    def set_turnout(self):
        return self._args.set_turnout


    @property
    def get_decoder(self):
        return self._args.get_decoder


    @property
    def get_mpu(self):
        return self._args.get_mpu


    @property
    def set_mpu_drive(self):
        return self._args.set_mpu_drive


    @property
    def read_cv(self):
        return self._args.read_cv


    @property
    def write_cv(self):
        return self._args.write_cv
