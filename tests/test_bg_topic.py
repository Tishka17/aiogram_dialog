import asyncio
from datetime import datetime

import pytest
from aiogram import Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from aiogram_dialog import (
    Dialog,
    DialogManager,
    StartMode,
    Window,
    setup_dialogs,
)
from aiogram_dialog.test_tools import BotClient, MockMessageManager
from aiogram_dialog.test_tools.memory_storage import JsonMemoryStorage
from aiogram_dialog.widgets.text import Format

TOPIC_ID = 42


class MainSG(StatesGroup):
    start = State()


class TopicMessageManager(MockMessageManager):
    def __init__(self):
        super().__init__()
        self.shown = []

    async def show_message(self, bot, new_message, old_message):
        self.shown.append((new_message.thread_id, new_message.text))
        return await super().show_message(bot, new_message, old_message)


class TopicClient(BotClient):
    def _new_message(self, text: str, reply_to: Message | None):
        return Message(
            message_id=self._new_message_id(),
            date=datetime.fromtimestamp(1234567890),
            chat=self.chat,
            from_user=self.user,
            text=text,
            reply_to_message=reply_to,
            message_thread_id=TOPIC_ID,
            is_topic_message=True,
        )


async def start(message: Message, dialog_manager: DialogManager):
    await dialog_manager.start(MainSG.start, mode=StartMode.RESET_STACK)


async def start_new_stack(message: Message, dialog_manager: DialogManager):
    await dialog_manager.start(MainSG.start, mode=StartMode.NEW_STACK)


async def update_bg(message: Message, dialog_manager: DialogManager):
    await dialog_manager.bg().update({"value": "updated"})


async def update_nested_bg(message: Message, dialog_manager: DialogManager):
    await dialog_manager.bg().bg().update({"value": "updated"})


async def start_outside_topic(message: Message, dialog_manager: DialogManager):
    await dialog_manager.bg(thread_id=None).start(MainSG.start)


async def getter(dialog_manager: DialogManager, **kwargs):
    return {"value": dialog_manager.dialog_data.get("value", "initial")}


@pytest.fixture
def message_manager():
    return TopicMessageManager()


@pytest.fixture
def client(message_manager):
    dp = Dispatcher(storage=JsonMemoryStorage())
    dp.message.register(start, CommandStart())
    dp.message.register(start_new_stack, Command("new_stack"))
    dp.message.register(update_bg, Command("update"))
    dp.message.register(update_nested_bg, Command("update_nested"))
    dp.message.register(start_outside_topic, Command("outside"))
    dp.include_router(Dialog(
        Window(Format("{value}"), state=MainSG.start, getter=getter),
    ))
    setup_dialogs(dp, message_manager=message_manager)
    return TopicClient(dp, chat_id=-1, chat_type="supergroup")


@pytest.mark.asyncio
@pytest.mark.parametrize("command", ["/update", "/update_nested"])
async def test_update_dialog_in_topic(client, message_manager, command):
    await client.send("/start")
    await client.send(command)
    await asyncio.sleep(0.02)

    assert message_manager.shown == [
        (TOPIC_ID, "initial"),
        (TOPIC_ID, "updated"),
    ]


@pytest.mark.asyncio
async def test_new_stack_in_topic(client, message_manager):
    await client.send("/new_stack")
    await asyncio.sleep(0.02)

    assert message_manager.shown == [(TOPIC_ID, "initial")]


@pytest.mark.asyncio
async def test_explicit_thread_id(client, message_manager):
    await client.send("/outside")
    await asyncio.sleep(0.02)

    assert message_manager.shown == [(None, "initial")]
