"""
Created on 16 Sep 2026

@author: Bruno Beloff (bbeloff@me.com)
"""

import unittest

from mrcs_control.cli.args.z21_args import Z21Args
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestZ21Args(MRCSTestCase):

    def test_set_mpu_drive_forward(self):
        args = self.parse_args(Z21Args, '-sm', '4', 'FWD', '128')
        self.assertEqual((4, 'FWD', 128), args.set_mpu_drive)
        self.assertTrue(args.has_command)

        cmd = args.command
        self.assertIsNotNone(cmd)
        self.assertEqual('XCommand:{header:LAN_X, x_header:LAN_X_SET_LOCO_FUNC, argv:[0x13, 0x4, 0x80]}', str(cmd))


    def test_set_mpu_drive_reverse_lowercase(self):
        args = self.parse_args(Z21Args, '-sm', '12', 'rev', '0')
        self.assertEqual((12, 'REV', 0), args.set_mpu_drive)
        self.assertTrue(args.has_command)

        cmd = args.command
        self.assertIsNotNone(cmd)
        self.assertEqual('XCommand:{header:LAN_X, x_header:LAN_X_SET_LOCO_FUNC, argv:[0x13, 0xc, 0x0]}', str(cmd))


    def test_set_mpu_drive_max_speed(self):
        args = self.parse_args(Z21Args, '-sm', '3', 'FWD', '255')
        self.assertEqual((3, 'FWD', 255), args.set_mpu_drive)
        self.assertEqual('XCommand:{header:LAN_X, x_header:LAN_X_SET_LOCO_FUNC, argv:[0x13, 0x3, 0xff]}',
                         str(args.command))


    def test_set_mpu_drive_invalid_addr(self):
        self.assertArgsRejected(Z21Args, '-sm', 'abc', 'FWD', '100')


    def test_set_mpu_drive_zero_addr(self):
        self.assertArgsRejected(Z21Args, '-sm', '0', 'FWD', '100')


    def test_set_mpu_drive_negative_addr(self):
        self.assertArgsRejected(Z21Args, '-sm', '-1', 'FWD', '100')


    def test_set_turnout(self):
        args = self.parse_args(Z21Args, '-st', '1', '0')
        self.assertEqual((1, 0), args.set_turnout)
        self.assertTrue(args.has_command)


    def test_set_turnout_invalid_addr(self):
        self.assertArgsRejected(Z21Args, '-st', '0', '0')

        self.assertArgsRejected(Z21Args, '-st', '-5', '0')

        self.assertArgsRejected(Z21Args, '-st', 'abc', '0')


    def test_get_decoder(self):
        args = self.parse_args(Z21Args, '-gd', '5')
        self.assertEqual(5, args.get_decoder)
        self.assertTrue(args.has_command)


    def test_get_decoder_invalid_addr(self):
        self.assertArgsRejected(Z21Args, '-gd', '0')

        self.assertArgsRejected(Z21Args, '-gd', '-1')

        self.assertArgsRejected(Z21Args, '-gd', 'abc')


    def test_get_mpu(self):
        args = self.parse_args(Z21Args, '-gm', '3')
        self.assertEqual(3, args.get_mpu)
        self.assertTrue(args.has_command)


    def test_get_mpu_invalid_addr(self):
        self.assertArgsRejected(Z21Args, '-gm', '0')

        self.assertArgsRejected(Z21Args, '-gm', '-2')

        self.assertArgsRejected(Z21Args, '-gm', 'xyz')


    def test_read_cv(self):
        args = self.parse_args(Z21Args, '-rc', '29')
        self.assertEqual(29, args.read_cv)
        self.assertTrue(args.has_command)


    def test_read_cv_invalid_addr(self):
        self.assertArgsRejected(Z21Args, '-rc', '0')

        self.assertArgsRejected(Z21Args, '-rc', '-10')

        self.assertArgsRejected(Z21Args, '-rc', 'foo')


    def test_set_mpu_drive_invalid_dir(self):
        self.assertArgsRejected(Z21Args, '-sm', '4', 'X', '100')


    def test_set_mpu_drive_invalid_speed_above_max(self):
        self.assertArgsRejected(Z21Args, '-sm', '4', 'FWD', '256')


    def test_set_mpu_drive_invalid_speed_below_min(self):
        self.assertArgsRejected(Z21Args, '-sm', '4', 'FWD', '-1')


    def test_set_mpu_drive_invalid_speed_non_integer(self):
        self.assertArgsRejected(Z21Args, '-sm', '4', 'FWD', 'fast')


    def test_no_set_mpu_drive(self):
        args = self.parse_args(Z21Args, '-m')
        self.assertIsNone(args.set_mpu_drive)
        self.assertFalse(args.has_command)


# --------------------------------------------------------------------------------------------------------------------

if __name__ == '__main__':
    unittest.main()
