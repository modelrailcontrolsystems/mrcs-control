
% ---------------------------------------------------------------------------------------------------------------------

add_conf(Turnout-Pos, ConfIn, ConfIn) :-
    member(Turnout-Pos, ConfIn), !.

add_conf(Turnout-NewPos, ConfIn, _) :-
    member(Turnout-OldPos, ConfIn),
    NewPos \= OldPos, !, fail.

add_conf(Conf, ConfIn, [Conf | ConfIn]). % Dynamically add Conf if missing


% ---------------------------------------------------------------------------------------------------------------------

% route_to_next_block/5: Next is the Block-Segment location entered on leaving block Start with Heading
%                         Start is a block label - the segment within Start is not significant
%                         Turnouts are assumed to be adjacent to block boundaries,
%                         so the exit link carries any constraints

route_to_next_block(Start, NextBlock-NextSegment, Heading, ConfIn, ConfOut) :-
    link(Start-_, NextBlock-NextSegment, _, Heading, ConfIn, ConfOut),
    NextBlock \== Start.


% ---------------------------------------------------------------------------------------------------------------------

% route/7: public entry point - waypoint lengths are measured from the start of the route

route(Start, End, TotalLength, Heading, Route, ConfIn, ConfOut) :-
    route(Start, End, 0, [Start], TotalLength, Heading, Route, ConfIn, ConfOut).


% route/9: Offset is the length of the route travelled before reaching Start
%          Visited is the list of segments already on the route (including Start) - prevents cycles
%          TotalLength is the length from the start of Start to the end of End (excluding Offset)

route(Start, Start, Offset, _, TotalLength, unassigned, [Start-Offset], Conf, Conf) :-
    segment(Start, TotalLength).

route(Start, End, Offset, Visited, TotalLength, Heading, [Start-Offset, End-WaypointLength], ConfIn, ConfOut) :-
    link(Start, End, LinkLength, Heading, ConfIn, ConfOut),
    \+ memberchk(End, Visited),
    segment(Start, StartLength), segment(End, EndLength),
    WaypointLength is Offset + StartLength + LinkLength,
    TotalLength is StartLength + LinkLength + EndLength.

route(Start, End, Offset, Visited, TotalLength, Heading, [Start-Offset | RemainingRoute], ConfIn, ConfOut) :-
    link(Start, Mid, LinkLength, Heading, ConfIn, ConfMid),
    \+ memberchk(Mid, Visited),
    segment(Start, StartLength),
    MidOffset is Offset + StartLength + LinkLength,
    route(Mid, End, MidOffset, [Mid | Visited], RemainingLength, Heading, RemainingRoute, ConfMid, ConfOut),
    TotalLength is StartLength + LinkLength + RemainingLength.
