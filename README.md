# ICDS Chat GUI

A Python desktop chat client and server from a Fall 2024 ICDS course project. This standalone copy is based on the archived **Final Project 4.0** folder. The client includes a Tkinter chat window, local account registration, Minesweeper, and a local leaderboard.

## Run locally

Use Python 3.11 or newer with Tkinter and a graphical desktop. Run `python3 -m tkinter` to check that Tk can open a window. From the project directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python chat_server.py
```

In each of two separate terminals, activate the same environment and start a client:

```sh
source .venv/bin/activate
python chat_cmdl_client.py
```

1. Register two different demo accounts, one at a time, and log in with both. Use disposable passwords.
2. Type `who` to list online users, then `c OTHER_USERNAME` to start a conversation. Wait until the other client displays the connection notice and send a short message in each direction.
3. Type `bye` to end the conversation. Try `time`, `p1` for the first sonnet, and `? WORD` to look up a word from a chat.
4. Choose **Play Minesweeper**. Click to reveal a cell and right-click to toggle a flag. A win saves the completion time. Choose **Show Leaderboard** in the chat window to view saved times.

## Verification

Python 3.11 checks passed for registration and login callbacks, duplicate login rejection, two-way messages over a local socket pair, chat commands and history, and Minesweeper and leaderboard logic. The checks substituted test widgets for the Tk windows and invoked the real server handlers without opening a TCP listener. Interactive desktop rendering and a TCP run with two visible clients still require a manual check. The three-or-more-user chat flow was not verified.

## Demo data

The default server address is `127.0.0.1:1112`. This classroom demo stores account passwords and chat history locally in plaintext and sends a plaintext copy of each message alongside the RSA demonstration. Use test accounts and messages for local demos. Generated account files, history indexes, scores, and caches are ignored by Git.
