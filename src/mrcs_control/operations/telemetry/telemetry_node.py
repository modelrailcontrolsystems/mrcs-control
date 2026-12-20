"""
Created on 6 Sep 2026

@author: Bruno Beloff (bbeloff@me.com)

A service that updates the aspect of each MPU

Test with:
mrcs_control_subscriber -v -s TEL.*.2
"""

from collections.abc import Callable

from mrcs_control.db.db_client import DbClient
from mrcs_control.equipment.motive_power_unit.persistent_mpu_telemetry import PersistentMPUTelemetry
from mrcs_control.messaging.mq_topology import MQTopology
from mrcs_control.operations.async_messaging_node import AsyncSubscriberNode
from mrcs_control.operations.motive_power_unit.mpu_node import MPUNode
from mrcs_control.operations.telemetry.telemetry_handler import TelemetryHandler
from mrcs_control.operations.telemetry.telemetry_node_identity import TelemetryNodeSerial
from mrcs_control.operations.track.track_node import TrackNode
from mrcs_core.data.json import JSONable
from mrcs_core.equipment.block.block_status import BlockStatus
from mrcs_core.equipment.equipment_enums import EquipmentType
from mrcs_core.equipment.equipment_identity import EquipmentFilter, EquipmentIdentifier
from mrcs_core.equipment.motive_power_unit.mpu_telemetry import MPUTelemetry
from mrcs_core.inventory.inventory import Inventory
from mrcs_core.layout.layout import Layout
from mrcs_core.messaging.message import Message
from mrcs_core.messaging.routing_key import PublicationRoutingKey, SubscriptionRoutingKey
from mrcs_core.operations.node_topology import NodeTopology
from mrcs_core.operations.telemetry.telemetry_response import TelemetryResponse


# TODO: subscribe to track power, because power off resets all speeds to zero
# --------------------------------------------------------------------------------------------------------------------

class TelemetryNode(AsyncSubscriberNode):
    """
    a service that updates the aspect of each MPU
    """


    @classmethod
    def id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.TEL, None, TelemetryNodeSerial.NODE)


    @classmethod
    def broadcast_id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.TEL, None, TelemetryNodeSerial.BROADCAST)


    @classmethod
    def command_id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.TEL, None, TelemetryNodeSerial.COMMAND)


    @classmethod
    def subscription_routing_keys(cls) -> list[SubscriptionRoutingKey]:
        return [
            SubscriptionRoutingKey(EquipmentFilter.any(), cls.id()),
            SubscriptionRoutingKey(EquipmentFilter.any(), cls.command_id()),
            SubscriptionRoutingKey(MPUNode.broadcast_id(), EquipmentFilter.any()),
            SubscriptionRoutingKey(TrackNode.broadcast_id(), EquipmentFilter.any())
        ]


    @classmethod
    def broadcast_routing_key(cls):
        return PublicationRoutingKey(cls.broadcast_id(), EquipmentFilter.any())


    @classmethod
    def command_routing_key(cls):
        return PublicationRoutingKey(cls.command_id(), EquipmentFilter.any())


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, ops: NodeTopology.ServiceConfiguration, layout: Layout, inventory: Inventory,
                 on_message: Callable[JSONable] | None = None):
        super().__init__(ops, MQTopology.SINGLE_PROCESS)

        self.__on_message = on_message

        self.__handler = TelemetryHandler(layout, inventory)
        self.handler.init()


    # ----------------------------------------------------------------------------------------------------------------

    def handle_startup(self):
        self.logger.info('ready')
        print(f'{self.handler}')


    def handle_message(self, message: Message):
        self.logger.debug(f'handle_message:{message}')

        try:
            if message.routing_key.target == self.command_id():
                response = self.handler.handle_command_message(message.body)
                self.__publish_response_message(message.origin, response)

            else:
                self.handler.handle_monitor_message(message)

            # print(f'{self.handler}')

            # if self.on_message:
            #     # noinspection calling-non-callable
            #     self.on_message(message)

        except Exception as exc:
            self.logger.warning(f'handle_message:{type(exc).__name__}:{exc} on:{message}')


    # ----------------------------------------------------------------------------------------------------------------

    def __publish_update_message(self, aspect: BlockStatus):
        self.logger.debug('publish_update_message')

        message = Message(self.broadcast_routing_key(), aspect)
        self.async_loop.create_task(self.publish(message))


    def __publish_response_message(self, origin: str, response: TelemetryResponse):
        self.logger.debug('publish_response_message')

        message = Message(self.command_routing_key(), response, origin=origin)
        self.async_loop.create_task(self.publish(message))


    # ----------------------------------------------------------------------------------------------------------------

    def clean(self) -> None:
        DbClient.set_client_db_mode(self.ops.db_mode)
        PersistentMPUTelemetry.recreate_tables()


    def find_all_telemetry(self) -> list[MPUTelemetry]:
        self.__setup()
        return PersistentMPUTelemetry.find_all()


    def run(self, *args, **kwargs) -> None:
        self.__setup()
        super().run()


    def __setup(self):
        DbClient.set_client_db_mode(self.ops.db_mode)
        PersistentMPUTelemetry.create_tables()


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def on_message(self):
        return self.__on_message


    @property
    def handler(self):
        return self.__handler


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        on_message = self.on_message.__name__
        routing_keys = '[' + ', '.join(map(str, self.subscription_routing_keys())) + ']'

        return (f'TelemetryNode:{{routing_keys:{routing_keys}, on_message:{on_message}, '
                f'ops:{self.ops}, mq_client:{self.mq_client}}}')
