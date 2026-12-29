"""
Created on 24 Oct 2026

@author: Bruno Beloff (bbeloff@me.com)

python -m unittest -v unit/operations/route/test_route_planner.py

https://realpython.com/python-testing/
https://www.jetbrains.com/help/pycharm/creating-tests.html
"""

import unittest

from mrcs_control.operations.route.route_planner import RoutePlanner
from mrcs_core.equipment.turnout.turnout_enums import TurnoutPosition
from mrcs_core.equipment.turnout.turnout_status import TurnoutStatus
from mrcs_core.layout.layout import Layout
from mrcs_core.layout.segment.segment_location import SegmentLocation
from mrcs_core.navigation.navigation import Heading
from mrcs_core.test_support.mrcs_test_case import MRCSTestCase


# --------------------------------------------------------------------------------------------------------------------

class TestLayoutProlog(MRCSTestCase):
    __layout = None


    @classmethod
    def setUpClass(cls):
        cls.__layout = cls.load_jsonable(Layout, 'test_001_layout.json', name='test_001')


    def test_routes(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        start = SegmentLocation('BS01', 'SG01')
        end = SegmentLocation('BS07', 'SG01')

        routes = planner.routes(start, end)
        self.assertEqual(2, len(routes))
        self.assertEqual('Route:{heading:UP{1}, length:2314, configuration:TurnoutConfiguration:{positions:'
                         '{TW02:P0, TW01:P0, TE02:P0, TE01:P0}}, waypoints:['
                         'Waypoint:{segment:SegmentLocation:{block_label:BS01, segment_label:SG01}, length:0}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:SG01}, length:140}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:TE01}, length:516}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BN04, segment_label:TE02}, length:711}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BN04, segment_label:SG02}, length:906}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BN05, segment_label:SG01}, length:967}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BN06, segment_label:SG01}, length:1341}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BN06, segment_label:TW02}, length:1404}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:TW01}, length:1599}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:SG02}, length:1794}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS07, segment_label:SG01}, length:2169}]}',
                         str(routes[0]))
        self.assertEqual('Route:{heading:UP{1}, length:2280, configuration:TurnoutConfiguration:{positions:'
                         '{TW01:P1, TE01:P1}}, waypoints:['
                         'Waypoint:{segment:SegmentLocation:{block_label:BS01, segment_label:SG01}, length:0}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:SG01}, length:140}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:TE01}, length:516}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS03, segment_label:SG01}, length:702}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS04, segment_label:SG01}, length:888}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS05, segment_label:SG01}, length:1388}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:TW01}, length:1574}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:SG02}, length:1760}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS07, segment_label:SG01}, length:2135}]}',
                         str(routes[1]))


    def test_shortest_route(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        start = SegmentLocation('BS01', 'SG01')
        end = SegmentLocation('BS07', 'SG01')

        route = planner.shortest_route(start, end)
        self.assertEqual('Route:{heading:UP{1}, length:2280, configuration:TurnoutConfiguration:{positions:'
                         '{TW01:P1, TE01:P1}}, waypoints:['
                         'Waypoint:{segment:SegmentLocation:{block_label:BS01, segment_label:SG01}, length:0}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:SG01}, length:140}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:TE01}, length:516}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS03, segment_label:SG01}, length:702}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS04, segment_label:SG01}, length:888}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS05, segment_label:SG01}, length:1388}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:TW01}, length:1574}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:SG02}, length:1760}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS07, segment_label:SG01}, length:2135}]}',
                         str(route))


    def test_constrained_routes(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        start = SegmentLocation('BS01', 'SG01')
        end = SegmentLocation('BS07', 'SG01')
        te01 = TurnoutStatus('TE01', 'BS02', 3, TurnoutPosition.P1)
        tw01 = TurnoutStatus('TW01', 'BS06', 2, TurnoutPosition.P1)

        routes = planner.routes(start, end, te01, tw01)
        self.assertEqual(1, len(routes))
        self.assertEqual('Route:{heading:UP{1}, length:2280, configuration:TurnoutConfiguration:{positions:'
                         '{TE01:P1, TW01:P1}}, waypoints:['
                         'Waypoint:{segment:SegmentLocation:{block_label:BS01, segment_label:SG01}, length:0}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:SG01}, length:140}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS02, segment_label:TE01}, length:516}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS03, segment_label:SG01}, length:702}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS04, segment_label:SG01}, length:888}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS05, segment_label:SG01}, length:1388}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:TW01}, length:1574}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS06, segment_label:SG02}, length:1760}, '
                         'Waypoint:{segment:SegmentLocation:{block_label:BS07, segment_label:SG01}, length:2135}]}',
                         str(routes[0]))


    def test_routes_to_next_block(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        routes = planner.routes_to_next_block('BS02', Heading.UP)
        self.assertEqual(2, len(routes))
        self.assertEqual('RouteToNext:{heading:UP{1}, length:571, configuration:TurnoutConfiguration:{positions:'
                         '{TE02:P0, TE01:P0}}, next_location:SegmentLocation:{block_label:BN04, segment_label:TE02}}',
                         str(routes[0]))
        self.assertEqual('RouteToNext:{heading:UP{1}, length:562, configuration:TurnoutConfiguration:{positions:'
                         '{TE01:P1}}, next_location:SegmentLocation:{block_label:BS03, segment_label:SG01}}',
                         str(routes[1]))


    def test_routes_to_next_block_down(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        routes = planner.routes_to_next_block('BS02', Heading.DOWN)
        self.assertEqual(1, len(routes))
        self.assertEqual('RouteToNext:{heading:DOWN{2}, length:562, configuration:TurnoutConfiguration:{positions:'
                         '{}}, next_location:SegmentLocation:{block_label:BS01, segment_label:SG01}}',
                         str(routes[0]))


    def test_routes_to_next_block_constrained(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        te01_p0 = TurnoutStatus('TE01', 'BS02', 3, TurnoutPosition.P0)
        te01_p1 = TurnoutStatus('TE01', 'BS02', 3, TurnoutPosition.P1)
        te02_p0 = TurnoutStatus('TE02', 'BN04', 4, TurnoutPosition.P0)

        routes = planner.routes_to_next_block('BS02', Heading.UP, te01_p0, te02_p0)
        self.assertEqual(1, len(routes))
        self.assertEqual('RouteToNext:{heading:UP{1}, length:571, configuration:TurnoutConfiguration:{positions:'
                         '{TE01:P0, TE02:P0}}, next_location:SegmentLocation:{block_label:BN04, segment_label:TE02}}',
                         str(routes[0]))

        routes = planner.routes_to_next_block('BS02', Heading.UP, te01_p1, te02_p0)
        self.assertEqual(1, len(routes))
        self.assertEqual('RouteToNext:{heading:UP{1}, length:562, configuration:TurnoutConfiguration:{positions:'
                         '{TE01:P1, TE02:P0}}, next_location:SegmentLocation:{block_label:BS03, segment_label:SG01}}',
                         str(routes[0]))


    def test_routes_to_next_block_end_of_line(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        routes = planner.routes_to_next_block('BS07', Heading.UP)
        self.assertEqual(1, len(routes))
        self.assertEqual('RouteToNext:{heading:UP{1}, length:145, configuration:TurnoutConfiguration:{positions:'
                         '{}}, next_location:None}', str(routes[0]))

        routes = planner.routes_to_next_block('BS01', Heading.DOWN)
        self.assertEqual(1, len(routes))
        self.assertEqual('RouteToNext:{heading:DOWN{2}, length:140, configuration:TurnoutConfiguration:{positions:'
                         '{}}, next_location:None}', str(routes[0]))


    def test_routes_to_next_block_blocked(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        te01_p0 = TurnoutStatus('TE01', 'BS02', 3, TurnoutPosition.P0)
        te01_p1 = TurnoutStatus('TE01', 'BS02', 3, TurnoutPosition.P1)

        self.assertEqual([], planner.routes_to_next_block('BS03', Heading.DOWN, te01_p0))
        self.assertEqual(1, len(planner.routes_to_next_block('BS03', Heading.DOWN, te01_p1)))


    def test_routes_to_next_block_unassigned_heading(self):
        layout = self.__layout
        planner = RoutePlanner.construct(layout)
        planner.initialise()

        with self.assertRaises(ValueError):
            planner.routes_to_next_block('BS02', Heading.UNASSIGNED)


# --------------------------------------------------------------------------------------------------------------------

if __name__ == "__main__":
    unittest.main()
