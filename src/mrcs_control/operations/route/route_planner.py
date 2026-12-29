"""
Created on 19 Oct 2026

@author: Bruno Beloff (bbeloff@me.com)

A prolog route finder
"""

from pathlib import Path
from typing import Self

import janus_swi as janus

from mrcs_core.equipment.turnout.turnout_configuration import TurnoutConfiguration
from mrcs_core.equipment.turnout.turnout_status import TurnoutStatus
from mrcs_core.layout.layout import Layout
from mrcs_core.layout.route.route import Route
from mrcs_core.layout.route.route_to_next import RouteToNext
from mrcs_core.layout.segment.prolog_link import PrologLink
from mrcs_core.layout.segment.prolog_segment import PrologSegment
from mrcs_core.layout.segment.segment_location import SegmentLocation
from mrcs_core.navigation.navigation import Heading
from mrcs_core.sys.logging import Logging


# TODO: ensure that there is only one prolog interpreter loaded - use a class field? - TEST first
# --------------------------------------------------------------------------------------------------------------------

class RoutePlanner(object):
    """
    A prolog route finder
    """

    __ROUTE_FILE = Path(__file__).parent / 'route.pro'


    @classmethod
    def construct(cls, layout: Layout) -> Self:
        return cls(layout.as_prolog_segments(), layout.as_prolog_links())


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, segments: list[PrologSegment], links: list[PrologLink]):
        self.__segments = segments
        self.__links = links
        self.__initialised = False

        self.__logger = Logging.getLogger()


    # ----------------------------------------------------------------------------------------------------------------

    def initialise(self):
        segments = list(map(repr, sorted(self.segments)))
        janus.consult('segments', data='\n'.join([':- dynamic segment/2, turnout/3.'] + segments))

        for segment in segments:
            self.logger.debug(repr(segment))

        janus.consult('links', data='\n'.join(map(repr, self.links)))

        for link in self.links:
            self.logger.debug(repr(link))

        janus.consult(str(self.__ROUTE_FILE))

        self.__initialised = True


    def routes(self, start: SegmentLocation, end: SegmentLocation, *turnouts: TurnoutStatus) -> list[Route]:
        if not self.initialised:
            raise RuntimeError('initialise before invoking route')

        conf_in = TurnoutConfiguration.construct_from_turnouts(*turnouts)
        params = {'Start': start.as_prolog(), 'End': end.as_prolog(), 'ConfIn': conf_in.as_prolog()}
        query = janus.query('route(Start, End, Length, Heading, Route, ConfIn, ConfOut)', params)

        try:
            routes = [Route.construct_from_prolog(pdict) for pdict in query]
        finally:
            query.close()

        return routes


    def shortest_route(self, start: SegmentLocation, end: SegmentLocation) -> Route | None:
        try:
            return min(self.routes(start, end))
        except ValueError:
            return None


    def routes_to_next_block(self, this_block_label: str, heading: Heading,
                             *turnouts: TurnoutStatus) -> list[RouteToNext]:
        if not self.initialised:
            raise RuntimeError('initialise before invoking routes_to_next_block')

        if not heading.is_assigned():
            raise ValueError(f'Cannot determine next block when heading is {heading.name}.')

        conf_in = TurnoutConfiguration.construct_from_turnouts(*turnouts)
        params = {'Start': this_block_label.lower(), 'H': heading.as_prolog(), 'ConfIn': conf_in.as_prolog()}

        # janus omits input bindings from its results - Heading is bound in the query so that RouteToNext can read it
        query = janus.query('Heading = H, route_to_next_block(Start, Next, Length, Heading, ConfIn, ConfOut)', params)

        try:
            routes = [RouteToNext.construct_from_prolog(pdict) for pdict in query]
        finally:
            query.close()

        return routes


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def segments(self):
        return self.__segments


    @property
    def links(self):
        return self.__links


    @property
    def initialised(self):
        return self.__initialised


    @property
    def logger(self):
        return self.__logger


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return f'RoutePlanner:{{segments:{self.segments}, links:{self.links}, initialised:{self.initialised}}}'
