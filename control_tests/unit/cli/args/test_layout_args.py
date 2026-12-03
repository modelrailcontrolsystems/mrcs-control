"""
Created on 16 Sep 2026

@author: Bruno Beloff (bbeloff@me.com)
"""

import unittest
from argparse import ArgumentParser, Namespace

from mrcs_control.cli.args.layout_actions import LayoutBlockReportAction, LayoutPlatformPathAction, \
    LayoutSegmentPathAction, LayoutStationReportAction
from mrcs_control.cli.args.layout_args import LayoutArgs
from mrcs_core.layout.platform.platform_location import PlatformLocation
from mrcs_core.layout.segment.segment_location import SegmentLocation
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestLayoutArgs(MRCSTestCase):

    # Mode flags -----------------------------------------------------------------------------------------------------

    def test_list(self):
        args = self.parse_args(LayoutArgs, '-l')
        self.assertTrue(args.list)
        self.assertIsNone(args.set_selected_layout)
        self.assertFalse(args.block_view)
        self.assertFalse(args.station_view)
        self.assertIsNone(args.segment_route)
        self.assertIsNone(args.platform_route)


    def test_set_selected_layout(self):
        args = self.parse_args(LayoutArgs, '-sl', 'shelf_001')
        self.assertFalse(args.list)
        self.assertEqual('shelf_001', args.set_selected_layout)
        self.assertFalse(args.block_view)
        self.assertFalse(args.station_view)
        self.assertIsNone(args.segment_route)
        self.assertIsNone(args.platform_route)


    def test_no_arguments(self):
        self.assertArgsRejected(LayoutArgs)


    def test_mutually_exclusive(self):
        self.assertArgsRejected(LayoutArgs, '-l', '-bv')


    # Block report ---------------------------------------------------------------------------------------------------

    def test_block_view_all(self):
        args = self.parse_args(LayoutArgs, '-bv')
        self.assertFalse(args.list)
        self.assertIsNone(args.set_selected_layout)
        self.assertTrue(args.block_view)
        self.assertIsNone(args.view_node_block)
        self.assertIsNone(args.view_node_segment)
        self.assertFalse(args.station_view)
        self.assertIsNone(args.segment_route)
        self.assertIsNone(args.platform_route)


    def test_block_view_wildcard(self):
        args = self.parse_args(LayoutArgs, '-bv', '*')
        self.assertTrue(args.block_view)
        self.assertIsNone(args.view_node_block)
        self.assertIsNone(args.view_node_segment)


    def test_block_view_block(self):
        args = self.parse_args(LayoutArgs, '-bv', 'BS01')
        self.assertTrue(args.block_view)
        self.assertEqual('BS01', args.view_node_block)
        self.assertIsNone(args.view_node_segment)


    def test_block_view_block_segment(self):
        args = self.parse_args(LayoutArgs, '-bv', 'BS01.SG02')
        self.assertTrue(args.block_view)
        self.assertEqual('BS01', args.view_node_block)
        self.assertEqual('SG02', args.view_node_segment)


    def test_block_view_too_many_arguments(self):
        self.assertArgsRejected(LayoutArgs, '-bv', 'BS01', 'SG02')


    def test_block_view_too_many_nodes(self):
        self.assertArgsRejected(LayoutArgs, '-bv', 'BS01.SG02.X')


    # Station report -------------------------------------------------------------------------------------------------

    def test_station_view_all(self):
        args = self.parse_args(LayoutArgs, '-sv')
        self.assertFalse(args.list)
        self.assertIsNone(args.set_selected_layout)
        self.assertFalse(args.block_view)
        self.assertTrue(args.station_view)
        self.assertIsNone(args.view_node_station)
        self.assertIsNone(args.view_node_platform)
        self.assertIsNone(args.segment_route)
        self.assertIsNone(args.platform_route)


    def test_station_view_wildcard(self):
        args = self.parse_args(LayoutArgs, '-sv', '*')
        self.assertTrue(args.station_view)
        self.assertIsNone(args.view_node_station)
        self.assertIsNone(args.view_node_platform)


    def test_station_view_station(self):
        args = self.parse_args(LayoutArgs, '-sv', 'TST')
        self.assertTrue(args.station_view)
        self.assertEqual('TST', args.view_node_station)
        self.assertIsNone(args.view_node_platform)


    def test_station_view_station_platform(self):
        args = self.parse_args(LayoutArgs, '-sv', 'TST.1')
        self.assertTrue(args.station_view)
        self.assertEqual('TST', args.view_node_station)
        self.assertEqual(1, args.view_node_platform)


    def test_station_view_station_platform_not_integer(self):
        self.assertArgsRejected(LayoutArgs, '-sv', 'TST.x')


    def test_station_view_station_platform_empty(self):
        self.assertArgsRejected(LayoutArgs, '-sv', 'TST.')


    def test_station_view_too_many_arguments(self):
        self.assertArgsRejected(LayoutArgs, '-sv', 'TST', '1')


    def test_station_view_too_many_nodes(self):
        self.assertArgsRejected(LayoutArgs, '-sv', 'TST.1.X')


    # Segment path ---------------------------------------------------------------------------------------------------

    def test_segment_route_up(self):
        args = self.parse_args(LayoutArgs, '-sr', 'B1.S1', 'B2.S2')
        self.assertFalse(args.list)
        self.assertIsNone(args.set_selected_layout)
        self.assertFalse(args.block_view)
        self.assertFalse(args.station_view)
        self.assertEqual(('B1.S1', 'B2.S2'), args.segment_route)
        self.assertEqual(SegmentLocation('B1', 'S1'), args.segment_route_start)
        self.assertEqual(SegmentLocation('B2', 'S2'), args.segment_route_end)
        self.assertIsNone(args.platform_route)
        self.assertIsNone(args.platform_route_start)
        self.assertIsNone(args.platform_route_end)


    def test_segment_route_invalid_start(self):
        self.assertArgsRejected(LayoutArgs, '-sr', 'B1', 'B2.S2')


    def test_segment_route_invalid_end(self):
        self.assertArgsRejected(LayoutArgs, '-sr', 'B1.S1', 'B2')


    def test_segment_route_too_many_nodes(self):
        self.assertArgsRejected(LayoutArgs, '-sr', 'B1.S1.X', 'B2.S2')

        self.assertArgsRejected(LayoutArgs, '-sr', 'B1.S1', 'B2.S2.X')


    def test_segment_route_missing_argument(self):
        self.assertArgsRejected(LayoutArgs, '-sr', 'B1.S1')


    # Platform path --------------------------------------------------------------------------------------------------

    def test_platform_route_up(self):
        args = self.parse_args(LayoutArgs, '-pr', 'Station.1', 'Station.2')
        self.assertFalse(args.list)
        self.assertIsNone(args.set_selected_layout)
        self.assertFalse(args.block_view)
        self.assertFalse(args.station_view)
        self.assertEqual(('Station.1', 'Station.2'), args.platform_route)
        self.assertEqual(PlatformLocation('Station', 1), args.platform_route_start)
        self.assertEqual(PlatformLocation('Station', 2), args.platform_route_end)
        self.assertIsNone(args.segment_route)
        self.assertIsNone(args.segment_route_start)
        self.assertIsNone(args.segment_route_end)


    def test_platform_route_down_lowercase(self):
        args = self.parse_args(LayoutArgs, '-pr', 'Station.1', 'Station.2')
        self.assertEqual(('Station.1', 'Station.2'), args.platform_route)
        self.assertEqual(PlatformLocation('Station', 1), args.platform_route_start)
        self.assertEqual(PlatformLocation('Station', 2), args.platform_route_end)


    def test_platform_route_invalid_start(self):
        self.assertArgsRejected(LayoutArgs, '-pr', 'Station', 'Station.2')


    def test_platform_route_invalid_end(self):
        self.assertArgsRejected(LayoutArgs, '-pr', 'Station.1', 'Station')


    def test_platform_route_too_many_nodes(self):
        self.assertArgsRejected(LayoutArgs, '-pr', 'Station.1.X', 'Station.2')

        self.assertArgsRejected(LayoutArgs, '-pr', 'Station.1', 'Station.2.X')


    def test_platform_route_missing_argument(self):
        self.assertArgsRejected(LayoutArgs, '-pr', 'Station.1')


    # Actions --------------------------------------------------------------------------------------------------------

    def test_segment_route_action_none_values(self):
        action = LayoutSegmentPathAction(option_strings=['-sr', '--segment-path'], dest='segment_route')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, None)
        self.assertFalse(hasattr(namespace, 'segment_route'))


    def test_platform_route_action_none_values(self):
        action = LayoutPlatformPathAction(option_strings=['-pr', '--platform-path'], dest='platform_route')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, None)
        self.assertFalse(hasattr(namespace, 'platform_route'))


    def test_station_view_action_none_values(self):
        action = LayoutStationReportAction(option_strings=['-sv', '--station-report'], dest='station_view')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, None)
        self.assertFalse(hasattr(namespace, 'station_view'))


    def test_station_view_action_stores_values(self):
        action = LayoutStationReportAction(option_strings=['-sv', '--station-report'], dest='station_view')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, 'TST.1')
        self.assertEqual('TST.1', namespace.station_view)


    def test_block_view_action_none_values(self):
        action = LayoutBlockReportAction(option_strings=['-bv', '--block-report'], dest='block_view')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, None)
        self.assertFalse(hasattr(namespace, 'block_view'))


    def test_block_view_action_stores_values(self):
        action = LayoutBlockReportAction(option_strings=['-bv', '--block-report'], dest='block_view')
        parser = ArgumentParser()
        namespace = Namespace()
        action(parser, namespace, 'BS01.SG02')
        self.assertEqual('BS01.SG02', namespace.block_view)


    # String representation ------------------------------------------------------------------------------------------

    def test_str(self):
        args = self.parse_args(LayoutArgs, '-sr', 'B1.S1', 'B2.S2')
        self.assertEqual("LayoutArgs:{list:False, set_selected_layout:None, block_abstract:False, "
                         "turnout_abstract:False, block_view:False, station_view:False, "
                         "segment_route:('B1.S1', 'B2.S2'), platform_route:None, "
                         "indent:None, verbose:False}", str(args))


    def test_str_block_view(self):
        args = self.parse_args(LayoutArgs, '-bv', 'BS01.SG02')
        self.assertEqual("LayoutArgs:{list:False, set_selected_layout:None, block_abstract:False, "
                         "turnout_abstract:False, block_view:True, station_view:False, segment_route:None, "
                         "platform_route:None, indent:None, verbose:False}", str(args))


# --------------------------------------------------------------------------------------------------------------------

if __name__ == '__main__':
    unittest.main()
