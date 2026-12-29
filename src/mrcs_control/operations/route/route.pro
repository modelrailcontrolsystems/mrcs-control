
% ---------------------------------------------------------------------------------------------------------------------

add_conf(Turnout-Pos, ConfIn, ConfIn) :-
    member(Turnout-Pos, ConfIn), !.

add_conf(Turnout-NewPos, ConfIn, _) :-
    member(Turnout-OldPos, ConfIn),
    NewPos \= OldPos, !, fail.

add_conf(Conf, ConfIn, [Conf | ConfIn]). % Dynamically add Conf if missing


% ---------------------------------------------------------------------------------------------------------------------

% segment_length/3: Length is the length of Segment, given turnout configuration Conf
%                   the length of a turnout segment depends on the position of its turnout -
%                   if the position is not in Conf, the shorter length is used

segment_length(Segment, _, Length) :-
    segment(Segment, Length).

segment_length(Block-Turnout, Conf, Length) :-
    turnout(Block-Turnout, P0Length, P1Length),
    (   memberchk(Turnout-p0, Conf) -> Length = P0Length
    ;   memberchk(Turnout-p1, Conf) -> Length = P1Length
    ;   Length is min(P0Length, P1Length)
    ).


% ---------------------------------------------------------------------------------------------------------------------

% route_to_next_block/6: Next is the Block-Segment location entered on leaving block Start with Heading
%                         Start is a block label
%                         Length is the length of Start as traversed with Heading - from its entry segment
%                         to the boundary with Next

route_to_next_block(Start, Next, Length, Heading, ConfIn, ConfOut) :-
    segment_length(Start-Entry, [], _),
    \+ link(Start-_, Start-Entry, Heading, _, _),           % Entry has no predecessor in Start for Heading
    block_exit(Start-Entry, Next, Length, Heading, ConfIn, ConfOut).


% block_exit/6: Next is the Block-Segment location entered on leaving the block of Segment with Heading
%               Next is none if the block has no exit with Heading, for any turnout configuration
%               Length is from the start of Segment to the block boundary
%               the length of each segment is found after its exit link, which sets the position of any turnout

block_exit(Block-Segment, none, Length, Heading, Conf, Conf) :-
    \+ link(Block-Segment, _, Heading, _, _),               % no exit for any configuration
    segment_length(Block-Segment, Conf, Length).

block_exit(Block-Segment, NextBlock-NextSegment, Length, Heading, ConfIn, ConfOut) :-
    link(Block-Segment, NextBlock-NextSegment, Heading, ConfIn, ConfOut),
    NextBlock \== Block,
    segment_length(Block-Segment, ConfOut, Length).

block_exit(Block-Segment, Next, Length, Heading, ConfIn, ConfOut) :-
    link(Block-Segment, Block-MidSegment, Heading, ConfIn, ConfMid),
    segment_length(Block-Segment, ConfMid, SegmentLength),
    block_exit(Block-MidSegment, Next, RemainingLength, Heading, ConfMid, ConfOut),
    Length is SegmentLength + RemainingLength.


% ---------------------------------------------------------------------------------------------------------------------

% route/7: public entry point - waypoint lengths are measured from the start of the route

route(Start, End, TotalLength, Heading, Route, ConfIn, ConfOut) :-
    route(Start, End, 0, [Start], TotalLength, Heading, Route, ConfIn, ConfOut).


% route/9: Offset is the length of the route travelled before reaching Start
%          Visited is the list of segments already on the route (including Start) - prevents cycles
%          TotalLength is the length from the start of Start to the end of End (excluding Offset)

route(Start, Start, Offset, _, TotalLength, unassigned, [Start-Offset], Conf, Conf) :-
    segment_length(Start, Conf, TotalLength).

route(Start, End, Offset, Visited, TotalLength, Heading, [Start-Offset, End-WaypointLength], ConfIn, ConfOut) :-
    link(Start, End, Heading, ConfIn, ConfOut),
    \+ memberchk(End, Visited),
    segment_length(Start, ConfOut, StartLength), segment_length(End, ConfOut, EndLength),
    WaypointLength is Offset + StartLength,
    TotalLength is StartLength + EndLength.

route(Start, End, Offset, Visited, TotalLength, Heading, [Start-Offset | RemainingRoute], ConfIn, ConfOut) :-
    link(Start, Mid, Heading, ConfIn, ConfMid),
    \+ memberchk(Mid, Visited),
    segment_length(Start, ConfMid, StartLength),
    MidOffset is Offset + StartLength,
    route(Mid, End, MidOffset, [Mid | Visited], RemainingLength, Heading, RemainingRoute, ConfMid, ConfOut),
    TotalLength is StartLength + RemainingLength.
