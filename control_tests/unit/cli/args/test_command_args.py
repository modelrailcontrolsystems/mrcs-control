"""
Created on 16 Sep 2026

@author: Bruno Beloff (bbeloff@me.com)
"""

import unittest
from argparse import ArgumentParser, Namespace

from mrcs_control.cli.args.command_args import CommandArgs
from mrcs_control.cli.args.command_group_actions import MPUDriveAction, TurnoutAction
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestCommandArgs(MRCSTestCase):

    def test_set_mpu_drive_forward(self):
        args = self.parse_args(CommandArgs, '-sm', '4', 'FWD', '128')
        self.assertEqual((4, 'FWD', 128), args.set_mpu_drive)
        self.assertTrue(args.has_command)

        cmd = args.command
        self.assertIsNotNone(cmd)
        self.assertEqual('XCommand:{header:LAN_X, x_header:LAN_X_SET_LOCO_FUNC, argv:[0x13, 0x4, 0x80]}', str(cmd))


    def test_set_mpu_drive_reverse_lowercase(self):
        args = self.parse_args(CommandArgs, '-sm', '12', 'rev', '0')
        self.assertEqual((12, 'REV', 0), args.set_mpu_drive)
        self.assertTrue(args.has_command)

        cmd = args.command
        self.assertIsNotNone(cmd)
        self.assertEqual('XCommand:{header:LAN_X, x_header:LAN_X_SET_LOCO_FUNC, argv:[0x13, 0xc, 0x0]}', str(cmd))


    def test_set_mpu_drive_max_speed(self):
        args = self.parse_args(CommandArgs, '-sm', '3', 'FWD', '255')
        self.assertEqual((3, 'FWD', 255), args.set_mpu_drive)
        self.assertEqual('XCommand:{header:LAN_X, x_header:LAN_X_SET_LOCO_FUNC, argv:[0x13, 0x3, 0xff]}',
                         str(args.command))


    def test_set_mpu_drive_invalid_addr(self):
        self.assertArgsRejected(CommandArgs, '-sm', 'abc', 'FWD', '100')


    def test_set_mpu_drive_zero_addr(self):
        self.assertArgsRejected(CommandArgs, '-sm', '0', 'FWD', '100')


    def test_set_mpu_drive_negative_addr(self):
        self.assertArgsRejected(CommandArgs, '-sm', '-1', 'FWD', '100')


    def test_set_turnout(self):
        args = self.parse_args(CommandArgs, '-st', '1', '0')
        self.assertEqual((1, 0), args.set_turnout)
        self.assertTrue(args.has_command)


    def test_set_turnout_invalid_addr(self):
        self.assertArgsRejected(CommandArgs, '-st', '0', '0')

        self.assertArgsRejected(CommandArgs, '-st', '-5', '0')

        self.assertArgsRejected(CommandArgs, '-st', 'abc', '0')


    def test_get_decoder(self):
        args = self.parse_args(CommandArgs, '-gd', '5')
        self.assertEqual(5, args.get_decoder)
        self.assertTrue(args.has_command)


    def test_get_decoder_invalid_addr(self):
        self.assertArgsRejected(CommandArgs, '-gd', '0')

        self.assertArgsRejected(CommandArgs, '-gd', '-1')

        self.assertArgsRejected(CommandArgs, '-gd', 'abc')


    def test_get_mpu(self):
        args = self.parse_args(CommandArgs, '-gm', '3')
        self.assertEqual(3, args.get_mpu)
        self.assertTrue(args.has_command)


    def test_get_mpu_invalid_addr(self):
        self.assertArgsRejected(CommandArgs, '-gm', '0')

        self.assertArgsRejected(CommandArgs, '-gm', '-2')

        self.assertArgsRejected(CommandArgs, '-gm', 'xyz')


    def test_read_cv(self):
        args = self.parse_args(CommandArgs, '-rc', '29')
        self.assertEqual(29, args.read_cv)
        self.assertTrue(args.has_command)


    def test_read_cv_invalid_addr(self):
        self.assertArgsRejected(CommandArgs, '-rc', '0')

        self.assertArgsRejected(CommandArgs, '-rc', '-10')

        self.assertArgsRejected(CommandArgs, '-rc', 'foo')


    def test_turnout_action_none_values(self):
        action = TurnoutAction(option_strings=['-st', '--set-turnout'], dest='set_turnout')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, None)
        self.assertFalse(hasattr(namespace, 'set_turnout'))


    def test_set_mpu_drive_invalid_dir(self):
        self.assertArgsRejected(CommandArgs, '-sm', '4', 'X', '100')


    def test_set_mpu_drive_invalid_speed_above_max(self):
        self.assertArgsRejected(CommandArgs, '-sm', '4', 'FWD', '256')


    def test_set_mpu_drive_invalid_speed_below_min(self):
        self.assertArgsRejected(CommandArgs, '-sm', '4', 'FWD', '-1')


    def test_set_mpu_drive_invalid_speed_non_integer(self):
        self.assertArgsRejected(CommandArgs, '-sm', '4', 'FWD', 'fast')


    def test_no_set_mpu_drive(self):
        args = self.parse_args(CommandArgs, '-m')
        self.assertIsNone(args.set_mpu_drive)
        self.assertFalse(args.has_command)


    def test_mpu_drive_action_none_values(self):
        action = MPUDriveAction(option_strings=['-sm', '--set-mpu-drive'], dest='set_mpu_drive')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, None)
        self.assertFalse(hasattr(namespace, 'set_mpu_drive'))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == '__main__':
    unittest.main()
