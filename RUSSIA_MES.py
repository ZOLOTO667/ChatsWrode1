from pywebio import start_server
from pywebio.input import *
from pywebio.output import *
from pywebio.session import run_async, run_js

import asyncio

chat_msgs = []
online_users = set()

max_messages_count = 100

async def main():
    global chat_msgs

    put_markdown("## Добро пожаловать в онлайн чат!\nИсходный код данного чата укладывается в 100 строк!")

    msg_box = output()
    put_scrollable(msg_box, height=300, keep_bottom=True)

    nickname = await input("войти в чат", required=True, placeholder="ваше имя", validate=lambda n: "такой ник уже есть" if n in online_users or n == '<>' else None)
    online_users.add(nickname)

    chat.msgs.append(('<>', f"'{nickname}' присоединился к чату!"))
    msg_box.append(put_markdown(f"{nickname}' присоединился к чату!"))

    refresh_task = run_async(refresh_msg(nickname, msg_box))

    while True:
        data = await input_group("новое сообщение", [
            input(placeholder="текст сообщения", name="msg"),
            actions(name="cmd",buttons=["отправить", {'label':"выйти из чата",'type':'cancel'}])
        ], validate=lambda m: ('msg', "Введите текст здесь!") if m["cmd"] == "отправить" and m["msg"] else None)

        if data is None:
            break

            msg_box.append(put_markdown(f"'{nickname}' : {data['msg']}"))
            chat_msgs.append((nickname, data['msg']))

    refresh_task.close()

    online_users.remove(nickname)
    toast("вы вышли из чата!")
    msg_box.append(put_markdown(f" пользователь '{nickname}' покинул чат!"))
    chat_msgs.append((f" пользователь '{nickname}' покинул чат!"))

    put_buttons(["перезайти"], onclick=lambda btn: run_js('window.location.reload('))

    async def refresh_msg(nickname, msg_box):
        global chat_msgs
        last_idx = len(chat_msgs)

        while True:
            await asyncio.sleep(1)

            for m in chat_msgs[last_idx:]:
                if m[0] != nickname:
                    msg_box.append(put_markdown(f"'{m[0]}':{m[1]}"))

            if len(chat_msgs) >= max_messages_count:
                chat_msgs = chat_msgs[len(chat_msgs)  // 2:]

            last_idx = len(chat_msgs)


if __name__ == "__main__":
    start_server(main, debug=True, port=8080, cdn=False)