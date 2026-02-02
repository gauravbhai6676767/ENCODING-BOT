

import os
from urllib.parse import unquote_plus

from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from .. import data
from ..utils.database.add_user import AddUserToDatabase
from ..utils.helper import check_chat

queue_callback_filter = filters.create(
    lambda _, __, query: query.data.startswith('queue+'))


async def get_title(i):
    try:
        msg = data[i]
        if msg.video:
            return msg.video.file_name
        elif msg.document:
            return msg.document.file_name
        elif msg.text:
            # Handle commands with URLs
            parts = msg.text.split()
            if len(parts) > 1:
                return str(unquote_plus(os.path.basename(parts[1])))
            return "Text Message"
        return "Unknown"
    except:
        return None


def queue_buttons(pos):
    if pos == 0:
        if len(data) > 1:
            button = [[InlineKeyboardButton(
                text='Next', callback_data="queue+1")]]
        else:
            button = [[InlineKeyboardButton(
                text='No Other Task', callback_data="queue+-1")]]
    else:
        if pos + 1 < len(data):
            button = [
                [
                    InlineKeyboardButton(
                        text='Previous', callback_data=f"queue+{pos-1}"),
                    InlineKeyboardButton(
                        text='Next', callback_data=f"queue+{pos+1}")
                ],
            ]
        else:
            button = [
                [
                    InlineKeyboardButton(
                        text='Previous', callback_data=f"queue+{pos-1}")
                ],
            ]
    return button


async def queue_answer(app, callback_query):
    pos = int(callback_query.data.split('+')[1])
    if pos == -1:
        await callback_query.answer("no task", show_alert=True)
        return

    if pos >= len(data):
        await callback_query.answer("Task no longer in queue", show_alert=True)
        return

    taskpos = pos+1
    size = len(data)
    tasktitle = await get_title(pos)
    await callback_query.edit_message_text(f"<b>{taskpos} of {size}</b>:\n\n{tasktitle}", reply_markup=InlineKeyboardMarkup(queue_buttons(pos)))


@Client.on_message(filters.command(['queue']))
async def queue_message(app, message):
    c = await check_chat(message, chat='Both')
    if not c:
        return
    await AddUserToDatabase(app, message)
    size = len(data)
    if size >= 1:
        tasktitle = await get_title(0)
        await message.reply_text(
            text=f"<b>1 of {size}</b>:\n\n{tasktitle}",
            reply_markup=InlineKeyboardMarkup(queue_buttons(0))
        )
    else:
        await message.reply_text('🥱 No Active Encodes.')


@Client.on_message(filters.command('clear'))
async def clear(app, message):
    c = await check_chat(message, chat='Sudo')
    if not c:
        return
    await AddUserToDatabase(app, message)
    if len(data) >= 1:
        current = data[0]
        data.clear()
        data.append(current)
        await message.reply('Purged all tasks!')
    else:
        await message.reply("🥱 No Active Encodes.")
