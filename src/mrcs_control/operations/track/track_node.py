"""
Created on 12 Aug 2026

@author: Bruno Beloff (bbeloff@me.com)

A service that manages track equipment

Notes:
* Because BlockVoltageReport and BlockOccupancyReport messages are received at different times, the
voltage reported in the published BlockStatus message may be incorrect. BlockStatus occupancy is the source of truth.

Test with:
mrcs_control_subscriber -v -s TRK.*.2
"""

from collections.abc import Callable

from mrcs_control.db.db_client import DbClient
from mrcs_control.dcc.z21.command.command import Command, XCommand
from mrcs_control.equipment.block.persistent_block_status import PersistentBlockStatus
from mrcs_control.equipment.track.persistent_track import PersistentTrack
from mrcs_control.equipment.turnout.persistent_turnout_status import PersistentTurnoutStatus
from mrcs_control.messaging.mq_topology import MQTopology
from mrcs_control.operations.alert.alert_node import AlertNode
from mrcs_control.operations.async_messaging_node import AsyncSubscriberNode
from mrcs_control.operations.control_router.control_router_node import ControlRouterNode
from mrcs_control.operations.track.track_message_handler import TrackMessageHandler
from mrcs_control.operations.track.track_node_identity import TrackNodeSerial
from mrcs_core.data.json import JSONable
from mrcs_core.equipment.alert.alert import Alert
from mrcs_core.equipment.block.block_status import BlockStatus
from mrcs_core.equipment.equipment_enums import CRT, EquipmentType
from mrcs_core.equipment.equipment_identity import EquipmentFilter, EquipmentIdentifier
from mrcs_core.equipment.track.track_enums import TrackMode
from mrcs_core.equipment.track.track_report import TrackReport
from mrcs_core.equipment.turnout.turnout_status import TurnoutStatus
from mrcs_core.layout.block.block_abstract import BlockAbstract
from mrcs_core.layout.segment.turnout_abstract import TurnoutAbstract
from mrcs_core.messaging.message import Message
from mrcs_core.messaging.routing_key import PublicationRoutingKey, SubscriptionRoutingKey
from mrcs_core.operations.node_topology import NodeTopology
from mrcs_core.sys.host import Host


# --------------------------------------------------------------------------------------------------------------------

class TrackNode(AsyncSubscriberNode):
    """
    a service that manages track equipment
    """


    @classmethod
    def id(cls):
        return EquipmentIdentifier(EquipmentType.TRK, None, TrackNodeSerial.NODE)


    @classmethod
    def broadcast_id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.TRK, None, TrackNodeSerial.TRACK_STATUS)


    @classmethod
    def alert_id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.TRK, None, TrackNodeSerial.ALERT)


    @classmethod
    def subscription_routing_keys(cls) -> list[SubscriptionRoutingKey]:
        subscriptions = [SubscriptionRoutingKey(EquipmentFilter.any(), cls.id())]

        for serial in [CRT.TRACK, CRT.TURNOUT, CRT.BLOCK]:
            router_filter = EquipmentFilter.construct(EquipmentType.CRT, None, serial)
            subscriptions.append(SubscriptionRoutingKey(router_filter, EquipmentFilter.any()))

        return subscriptions


    @classmethod
    def control_routing_key(cls):
        return PublicationRoutingKey(cls.id(), ControlRouterNode.id())


    @classmethod
    def broadcast_routing_key(cls):
        return PublicationRoutingKey(cls.broadcast_id(), EquipmentFilter.any())


    @classmethod
    def alert_routing_key(cls):
        return PublicationRoutingKey(cls.broadcast_id(), AlertNode.id())


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def track_state(cls) -> TrackReport:
        return PersistentTrack.load(Host)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, ops: NodeTopology.ServiceConfiguration, on_message: Callable[JSONable] | None = None):
        super().__init__(ops, MQTopology.COMMON_DURABLE_SHARED)

        self.__on_message = on_message
        self.__handler = TrackMessageHandler(self.publish_update_message, self.publish_alert_message)


    # ----------------------------------------------------------------------------------------------------------------

    def handle_startup(self):
        self.__publish_startup_messages()
        self.logger.info('ready')


    def handle_message(self, message: Message):
        self.logger.debug(f'handle_message:{message}')

        try:
            if message.routing_key.target == self.id():
                self.logger.info(f'received command:{message.body}')
                # TODO: act on commands
                return

            self.handler.handle_control_router_message(message)

            if self.on_message:
                # noinspection calling-non-callable
                self.on_message(message)

        except Exception as exc:
            self.logger.warning(f'handle_message:{type(exc).__name__}:{exc} on:{message}')


    # ----------------------------------------------------------------------------------------------------------------

    def __publish_startup_messages(self):
        self.logger.debug('publish_startup_messages')

        message = Message(self.control_routing_key(), XCommand.lan_x_track_power(TrackMode.COMMAND_ENQUIRE))
        self.async_loop.create_task(self.publish(message))

        for turnout in PersistentTurnoutStatus.find_all():
            message = Message(self.broadcast_routing_key(), turnout)
            self.async_loop.create_task(self.publish(message))

        message = Message(self.control_routing_key(), Command.lan_can_detector())
        self.async_loop.create_task(self.publish(message))


    def publish_update_message(self, status: BlockStatus | TrackReport | TurnoutStatus):
        self.logger.debug('publish_update_message')

        message = Message(self.broadcast_routing_key(), status)
        self.async_loop.create_task(self.publish(message))


    def publish_alert_message(self, alert: Alert):
        self.logger.debug('publish_alert_message')

        message = Message(self.alert_routing_key(), alert)
        self.async_loop.create_task(self.publish(message))


    # ----------------------------------------------------------------------------------------------------------------

    def populate(self, blocks: BlockAbstract, turnouts: TurnoutAbstract) -> None:
        DbClient.set_client_db_mode(self.ops.db_mode)
        PersistentBlockStatus.recreate_tables()
        PersistentTurnoutStatus.recreate_tables()

        for block in blocks.items:
            PersistentBlockStatus.narrow(block).save()

        for turnout in turnouts.items:
            PersistentTurnoutStatus.narrow(turnout).save()


    def find_all_blocks(self) -> list[PersistentBlockStatus]:
        self.__setup()
        return PersistentBlockStatus.find_all()


    def find_all_turnouts(self) -> list[PersistentTurnoutStatus]:
        self.__setup()
        return PersistentTurnoutStatus.find_all()


    def run(self, *args, **kwargs) -> None:
        self.__setup()
        super().run()


    def __setup(self):
        DbClient.set_client_db_mode(self.ops.db_mode)
        PersistentBlockStatus.create_tables()
        PersistentTurnoutStatus.create_tables()


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def on_message(self):
        return self.__on_message


    @property
    def handler(self):
        return self.__handler


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        on_message = self.on_message.__name__ if self.on_message else None
        routing_keys = '[' + ', '.join(map(str, self.subscription_routing_keys())) + ']'

        return (f'TrackNode:{{routing_keys:{routing_keys}, on_message:{on_message}, '
                f'ops:{self.ops}, mq_client:{self.mq_client}}}')
