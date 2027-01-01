"""
Created on 31 Aug 2026

@author: Bruno Beloff (bbeloff@me.com)

A service that manages motive power units

Test with:
mrcs_control_subscriber -v -s MPU.*.002
"""

from collections.abc import Callable

from mrcs_control.db.db_client import DbClient
from mrcs_control.equipment.motive_power_unit.persistent_mpu_status import PersistentMPUStatus
from mrcs_control.messaging.mq_topology import MQTopology
from mrcs_control.operations.async_messaging_node import AsyncSubscriberNode
from mrcs_control.operations.control_router.control_router_node import ControlRouterNode
from mrcs_control.operations.motive_power_unit.mpu_handler import MPUHandler
from mrcs_control.operations.motive_power_unit.mpu_node_identity import MPUNodeSerial
from mrcs_core.data.json import JSONable
from mrcs_core.equipment.equipment_enums import CRT, EquipmentType
from mrcs_core.equipment.equipment_identity import EquipmentFilter, EquipmentIdentifier
from mrcs_core.equipment.motive_power_unit.mpu_status import MPUStatus
from mrcs_core.inventory.inventory import Inventory
from mrcs_core.inventory.motive_power_unit.mpu_abstract import MPUAbstract
from mrcs_core.messaging.message import Message
from mrcs_core.messaging.routing_key import PublicationRoutingKey, SubscriptionRoutingKey
from mrcs_core.operations.node_topology import NodeTopology


# --------------------------------------------------------------------------------------------------------------------

class MPUNode(AsyncSubscriberNode):
    """
    a service that manages motive power units
    """


    @classmethod
    def id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.MPU, None, MPUNodeSerial.NODE)


    @classmethod
    def broadcast_id(cls) -> EquipmentIdentifier:
        return EquipmentIdentifier(EquipmentType.MPU, None, MPUNodeSerial.BROADCAST)


    @classmethod
    def router_filter(cls):
        return EquipmentFilter(EquipmentType.CRT, None, CRT.MPU)


    @classmethod
    def subscription_routing_keys(cls) -> list[SubscriptionRoutingKey]:
        return [
            SubscriptionRoutingKey(EquipmentFilter.any(), cls.id()),
            SubscriptionRoutingKey(cls.router_filter(), EquipmentFilter.any())
        ]


    @classmethod
    def control_routing_key(cls):
        return PublicationRoutingKey(cls.id(), ControlRouterNode.id())


    @classmethod
    def broadcast_routing_key(cls):
        return PublicationRoutingKey(cls.broadcast_id(), EquipmentFilter.any())


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, ops: NodeTopology.ServiceConfiguration, inventory: Inventory,
                 on_message: Callable[JSONable] | None = None):
        super().__init__(ops, MQTopology.COMMON_DURABLE_SHARED)

        self.__on_message = on_message
        self.__handler = MPUHandler(inventory, self.publish_update_message)


    # ----------------------------------------------------------------------------------------------------------------

    def handle_startup(self):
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

    def publish_update_message(self, status: MPUStatus):
        self.logger.debug('publish_update_message')

        message = Message(self.broadcast_routing_key(), status)
        self.async_loop.create_task(self.publish(message))


    # ----------------------------------------------------------------------------------------------------------------

    def populate(self, mpus: MPUAbstract) -> None:
        DbClient.set_client_db_mode(self.ops.db_mode)
        PersistentMPUStatus.recreate_tables()

        for mpu in mpus.items:
            PersistentMPUStatus.narrow(mpu).save()


    def find_all_mpus(self) -> list[PersistentMPUStatus]:
        self.__setup()
        return PersistentMPUStatus.find_all()


    def run(self, *args, **kwargs) -> None:
        self.__setup()
        super().run()


    def __setup(self):
        DbClient.set_client_db_mode(self.ops.db_mode)
        PersistentMPUStatus.create_tables()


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

        return (f'MPUNode:{{routing_keys:{routing_keys}, on_message:{on_message} '
                f'ops:{self.ops}, mq_client:{self.mq_client}}}')
