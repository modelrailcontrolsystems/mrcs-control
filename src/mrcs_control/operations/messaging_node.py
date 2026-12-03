"""
Created on 4 Jan 2026

@author: Bruno Beloff (bbeloff@me.com)

Abstract blocking messaging nodes
"""

from abc import ABC, abstractmethod
from typing import Generic, Self, TypeVar

from mrcs_control.messaging.mq_client import MQClient, MQPublisher, MQSubscriber
from mrcs_control.messaging.mq_topology import MQTopology
from mrcs_core.data.json import JSONify
from mrcs_core.equipment.equipment_identity import EquipmentIdentifier
from mrcs_core.messaging.message import Message
from mrcs_core.messaging.routing_key import SubscriptionRoutingKey
from mrcs_core.operations.node_topology import NodeTopology
from mrcs_core.sys.logging import Logging


# --------------------------------------------------------------------------------------------------------------------

ClientT = TypeVar('ClientT', bound=MQClient)


# --------------------------------------------------------------------------------------------------------------------

class MessagingNode(Generic[ClientT], ABC):
    """
    An abstract blocking messaging node
    """


    @classmethod
    @abstractmethod
    def id(cls) -> EquipmentIdentifier:
        pass


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, ops: NodeTopology.ServiceConfiguration, mq_client: ClientT):
        if not isinstance(ops, NodeTopology.ServiceConfiguration):
            raise TypeError(
                'ops must be a NodeTopology.ServiceConfiguration instance; '
                f'got {type(ops).__name__}. Use NodeTopology.<MODE>.value.'
            )

        self.__ops = ops
        self.__mq_client = mq_client

        self.__logger = Logging.getLogger()


    # ----------------------------------------------------------------------------------------------------------------

    @property
    def ops(self):
        return self.__ops


    @property
    def mq_client(self) -> ClientT:
        return self.__mq_client


    @mq_client.setter
    def mq_client(self, mq_client: ClientT):
        self.__mq_client = mq_client


    @property
    def logger(self):
        return self.__logger


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        return f'{self.__class__.__name__}:{{ops:{self.ops}, mq_client:{self.mq_client}}}'


# --------------------------------------------------------------------------------------------------------------------

class PublisherNode(MessagingNode[MQPublisher], ABC):
    """
    a messaging node that can publish
    """


    @classmethod
    def construct(cls, ops: NodeTopology.ServiceConfiguration) -> Self:
        return cls(ops)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, ops: NodeTopology.ServiceConfiguration):
        mq_client = MQPublisher.construct_pub(ops.mq_mode)
        super().__init__(ops, mq_client)


# --------------------------------------------------------------------------------------------------------------------

class SubscriberNode(MessagingNode[MQSubscriber], ABC):
    """
    a blocking messaging node that can publish and subscribe
    """


    @classmethod
    @abstractmethod
    def subscription_routing_keys(cls) -> list[SubscriptionRoutingKey]:
        pass


    # ----------------------------------------------------------------------------------------------------------------

    @classmethod
    def construct(cls, ops: NodeTopology.ServiceConfiguration, queuing: MQTopology) -> Self:
        return cls(ops, queuing)


    # ----------------------------------------------------------------------------------------------------------------

    def __init__(self, ops: NodeTopology.ServiceConfiguration, queuing: MQTopology):
        mq_client = MQSubscriber.construct_sub(ops.mq_mode, queuing, self.id(), self.handle_message)
        super().__init__(ops, mq_client)


    # ----------------------------------------------------------------------------------------------------------------

    @abstractmethod
    def subscribe(self) -> None:
        pass


    @abstractmethod
    def handle_message(self, message: Message) -> None:
        pass


    # ----------------------------------------------------------------------------------------------------------------

    def drain(self) -> int | None:
        self.logger.debug('SubscriberNode - drain')

        if self.mq_client.queue_config.exclusive:
            return None

        if not self.mq_client.is_connected:
            self.mq_client.connect()

        return self.mq_client.queue_purge()


    def close(self) -> None:
        self.mq_client.close()


    # ----------------------------------------------------------------------------------------------------------------

    def __str__(self, *args, **kwargs):
        routing_keys = [JSONify.as_jdict(key) for key in self.subscription_routing_keys()]

        return (f'{self.__class__.__name__}:{{routing_keys:{routing_keys}, '
                f'ops:{self.ops}, mq_client:{self.mq_client}}}')
