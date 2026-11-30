#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Import all the required modules
import threading
import select
from tkinter import *
from tkinter import font
from tkinter import ttk
from tkinter import messagebox
from chat_utils import *
from minesweeper import Minesweeper
import json

from leaderboard import Leaderboard

# GUI class for the chat
class GUI:
    # Constructor method
    def __init__(self, send, recv, sm, s):
        # Chat window which is currently hidden
        self.Window = Tk()
        self.Window.withdraw()
        self.send = send
        self.recv = recv
        self.sm = sm
        self.socket = s
        self.my_msg = ""
        self.system_msg = ""
        self.load_users()
        self.entry_name = None
        self.entry_password = None

    def load_users(self):
        try:
            with open("users.json", "r") as file:
                self.users = json.load(file)
        except FileNotFoundError:
            self.users = {}

    def save_users(self):
        with open("users.json", "w") as file:
            json.dump(self.users, file)

    def login(self):
        # Login window
        self.login = Toplevel()
        self.login.title("Login")
        self.login.protocol("WM_DELETE_WINDOW", self.quit_program)
        self.login.resizable(width=False, height=False)
        self.login.configure(width=400, height=350, bg="#2C3E50")

        # Title label with improved font and alignment
        self.pls1 = Label(self.login, text="Please login to continue", justify=CENTER,
                        font=("Helvetica", 16, 'bold'), fg="#ECF0F1", bg="#2C3E50")
        self.pls1.place(relheight=0.15, relx=0.2, rely=0.07)

        # Username and password labels
        self.label_name = Label(self.login, text="Username: ", font=("Helvetica", 14),
                            fg="#ECF0F1", bg="#2C3E50")
        self.label_name.place(relheight=0.2, relx=0.1, rely=0.2)

        self.label_password = Label(self.login, text="Password: ", font=("Helvetica", 14),
                                fg="#ECF0F1", bg="#2C3E50")
        self.label_password.place(relheight=0.2, relx=0.1, rely=0.4)

        # Username and password entry fields
        self.entry_name = Entry(self.login, font=("Helvetica", 14), fg="#2C3E50",
                            bg="#ECF0F1", bd=2)
        self.entry_name.place(relwidth=0.6, relheight=0.1, relx=0.35, rely=0.25)

        self.entry_password = Entry(self.login, font=("Helvetica", 14), fg="#2C3E50",
                                bg="#ECF0F1", bd=2, show="*")
        self.entry_password.place(relwidth=0.6, relheight=0.1, relx=0.35, rely=0.45)

        self.entry_name.focus()

        # Login and Signup buttons with styling
        self.button_login = Button(self.login, text="Login", font=("Helvetica", 14, 'bold'),
                                bg="#3498DB", activebackground="#2980B9", relief="raised",
                                command=lambda: self.goAhead(self.entry_name.get(),
                                                            self.entry_password.get()))
        self.button_login.place(relx=0.3, rely=0.65, relwidth=0.35, relheight=0.1)

        self.button_signup = Button(self.login, text="Sign Up", font=("Helvetica", 14, 'bold'),
                                bg="#27AE60", activebackground="#1F7A47", relief="raised",
                                command=self.signup_window)
        self.button_signup.place(relx=0.6, rely=0.65, relwidth=0.35, relheight=0.1)

        self.Window.mainloop()

    def signup_window(self):
        self.signup = Toplevel()
        self.signup.title("Sign Up")
        self.signup.resizable(width=False, height=False)
        self.signup.configure(width=400, height=350, bg="#2C3E50")

        self.pls2 = Label(self.signup,
                        text="Please enter a password with more than 5 characters",
                        justify=CENTER, font=("Helvetica", 12), fg="#ECF0F1", bg="#2C3E50")
        self.pls2.place(relheight=0.15, relx=0.2, rely=0.07)

        # Username field
        self.label_username_signup = Label(self.signup, text="Username: ",
                                        font=("Helvetica", 14), fg="#ECF0F1", bg="#2C3E50")
        self.label_username_signup.place(relheight=0.1, relx=0.15, rely=0.2)

        self.entry_username_signup = Entry(self.signup, font=("Helvetica", 14),
                                        fg="#2C3E50", bg="#ECF0F1", bd=2)
        self.entry_username_signup.place(relwidth=0.5, relheight=0.1, relx=0.4, rely=0.2)

        # Password field
        self.label_password_signup = Label(self.signup, text="Password: ",
                                        font=("Helvetica", 14), fg="#ECF0F1", bg="#2C3E50")
        self.label_password_signup.place(relheight=0.1, relx=0.15, rely=0.4)

        self.entry_password_signup = Entry(self.signup, font=("Helvetica", 14),
                                        fg="#2C3E50", bg="#ECF0F1", bd=2, show="*")
        self.entry_password_signup.place(relwidth=0.5, relheight=0.1, relx=0.4, rely=0.4)

        # Confirm password field
        self.label_password2_signup = Label(self.signup, text="Confirm Password: ",
                                        font=("Helvetica", 14), fg="#ECF0F1", bg="#2C3E50")
        self.label_password2_signup.place(relheight=0.1, relx=0.1, rely=0.6)

        self.entry_password2_signup = Entry(self.signup, font=("Helvetica", 14),
                                        fg="#2C3E50", bg="#ECF0F1", bd=2, show="*")
        self.entry_password2_signup.place(relwidth=0.5, relheight=0.1, relx=0.4, rely=0.6)

        # Sign up button
        self.button_signup = Button(self.signup, text="Sign Up",
                                font=("Helvetica", 14, 'bold'),
                                bg="#27AE60", activebackground="#1F7A47",
                                relief="raised", command=self.sign_up)
        self.button_signup.place(relx=0.35, rely=0.75, relwidth=0.3, relheight=0.1)

    def sign_up(self):
        username = self.entry_username_signup.get()
        password = self.entry_password_signup.get()
        confirm_password = self.entry_password2_signup.get()

        if username in self.users.keys():
            messagebox.showerror("Error", "Username already exists, please change a name")
            return

        if len(password) < 6:
            messagebox.showerror("Error",
                                "Password is too short: it must be more than 5 characters!")
            return

        if password != confirm_password:
            messagebox.showerror("Error",
                                "It seems you entered a different password, try again!")
            return

        self.users[username] = password
        self.save_users()
        messagebox.showinfo("Success", "Sign-up Successful")
        self.signup.destroy()

    def goAhead(self, name, password):
        if len(name) == 0 or name not in self.users.keys():
            messagebox.showerror("Error", "User does not exist, please sign up first!")
            return

        if password != self.users[name]:
            messagebox.showerror("Error", "Incorrect password!")
            return

        if len(name) > 0:
            msg = json.dumps({"action": "login", "name": name})
            self.send(msg)
            response = json.loads(self.recv())
            if response["status"] == "duplicate":
                messagebox.showerror("Error", "This username is already online.")
                return
            if response["status"] == 'ok':
                self.login.destroy()
                self.sm.set_state(S_LOGGEDIN)
                self.sm.set_myname(name)
                self.layout(name)
                self.textCons.config(state=NORMAL)
                self.textCons.insert(END, menu + "\n\n")
                self.textCons.config(state=DISABLED)
                self.textCons.see(END)

                process = threading.Thread(target=self.proc)
                process.daemon = True
                process.start()

    def layout(self, name):
        self.name = name
        # To show chat window
        self.Window.deiconify()
        self.Window.title("CHATROOM")
        self.Window.resizable(width=False, height=False)
        self.Window.configure(width=470, height=550, bg="#17202A")

        # Header frame for user name and minesweeper button
        self.headerFrame = Frame(self.Window, bg="#17202A")
        self.headerFrame.place(relwidth=1, height=40)

        self.labelHead = Label(self.headerFrame, bg="#17202A", fg="#EAECEE",
                            text=self.name, font="Helvetica 13 bold", pady=5)
        self.labelHead.pack(side=LEFT, padx=10)

        # Add Minesweeper button in header
        self.minesweeper_button = Button(self.headerFrame, text="Play Minesweeper",
                                        font="Helvetica 10", bg="#3498DB",
                                        activebackground="#2980B9",
                                        command=self.open_minesweeper)

        self.minesweeper_button.pack(side=RIGHT, padx=10)

        self.leaderboard_button = Button(self.headerFrame, text="Show Leaderboard",
                                         font="Helvetica 10", bg="#27AE60",
                                         activebackground="#1F7A47",
                                         command=self.show_leaderboard)
        self.leaderboard_button.pack(side=RIGHT, padx=10)

        self.line = Label(self.Window, width=450, bg="#ABB2B9")
        self.line.place(relwidth=1, rely=0.07, relheight=0.012)

        self.textCons = Text(self.Window, width=20, height=2,
                            bg="#17202A", fg="#EAECEE",
                            font="Helvetica 14", padx=5, pady=5)
        self.textCons.place(relheight=0.745, relwidth=1, rely=0.08)

        self.labelBottom = Label(self.Window, bg="#ABB2B9", height=80)
        self.labelBottom.place(relwidth=1, rely=0.825)

        self.entryMsg = Entry(self.labelBottom, bg="#2C3E50",
                            fg="#EAECEE", font="Helvetica 13")
        self.entryMsg.place(relwidth=0.74, relheight=0.06,
                        rely=0.008, relx=0.011)
        self.entryMsg.focus()
        #creat a quit button
        self.quit_button = Button(self.headerFrame, text="Quit",
                                  font="Helvetica 10", bg="#E74C3C",
                                  activebackground="#C0392B",
                                  command=self.quit_chat)
        self.quit_button.pack(side=RIGHT, padx=10)

        self.line = Label(self.Window, width=450, bg="#ABB2B9")
        self.line.place(relwidth=1, rely=0.07, relheight=0.012)

        self.textCons = Text(self.Window, width=20, height=2,
                             bg="#17202A", fg="#EAECEE",
                             font="Helvetica 14", padx=5, pady=5)
        self.textCons.place(relheight=0.745, relwidth=1, rely=0.08)

        self.labelBottom = Label(self.Window, bg="#ABB2B9", height=80)
        self.labelBottom.place(relwidth=1, rely=0.825)

        self.entryMsg = Entry(self.labelBottom, bg="#2C3E50",
                              fg="#EAECEE", font="Helvetica 13")
        self.entryMsg.place(relwidth=0.74, relheight=0.06,
                            rely=0.008, relx=0.011)
        self.entryMsg.focus()
        # Bind Enter key to send message
        self.entryMsg.bind("<Return>", lambda event: self.sendButton(self.entryMsg.get()))

        # Create a Send Button
        self.buttonMsg = Button(self.labelBottom, text="Send",
                            font="Helvetica 10 bold", width=20,
                            bg="#ABB2B9",
                            command=lambda: self.sendButton(self.entryMsg.get()))
        self.buttonMsg.place(relx=0.77, rely=0.008,
                            relheight=0.06, relwidth=0.22)

        self.textCons.config(cursor="arrow")

        # Create a scroll bar
        scrollbar = Scrollbar(self.textCons)
        scrollbar.place(relheight=1, relx=0.974)
        scrollbar.config(command=self.textCons.yview)
        self.textCons.config(state=DISABLED)

    def quit_program(self):
        """Quit the program."""
        self.sm.set_state(S_OFFLINE)
        self.Window.destroy()

    def quit_chat(self):
        """Send quit action and reset chat state."""
        self.sm.set_state(S_OFFLINE)
        self.quit_program()
    def open_minesweeper(self):
        # Open the Minesweeper game in a new window
        username = self.sm.get_myname()
        minesweeper_window = Toplevel(self.Window)
        Minesweeper(minesweeper_window, lambda: minesweeper_window.destroy(),username, rows=16, cols=16, mines=40)

    def sendButton(self, msg):
        self.textCons.config(state=DISABLED)
        self.my_msg = msg
        self.entryMsg.delete(0, END)

    def proc(self):
        while self.sm.get_state() != S_OFFLINE:
            read, _, _ = select.select([self.socket], [], [], CHAT_WAIT)
            peer_msg = self.recv() if self.socket in read else ""
            if read and not peer_msg:
                self.Window.after(0, self.quit_program)
                return
            message, self.my_msg = self.my_msg, ""
            if message or peer_msg:
                output = self.sm.proc(message, peer_msg)
                if output:
                    self.Window.after(0, self.show_chat_output, output)
                if self.sm.get_state() == S_OFFLINE:
                    self.Window.after(0, self.quit_program)

    def show_chat_output(self, output):
        self.textCons.config(state=NORMAL)
        self.textCons.insert(END, output + "\n\n")
        self.textCons.config(state=DISABLED)
        self.textCons.see(END)


    def show_leaderboard(self):
        leaderboard_window = Toplevel(self.Window)
        leaderboard_window.title("Leaderboard")
        leaderboard_window.geometry("400x400")
        leaderboard_window.configure(bg='white')

        leaderboard = Leaderboard.load()

        Label(leaderboard_window, text="Leaderboard", font=("Helvetica", 16, "bold"), bg="white", fg="black").pack(
            pady=10)

        for idx, entry in enumerate(leaderboard, start=1):
            text = f"{idx}. {entry['username']} - {entry['time']} seconds"
            Label(leaderboard_window, text=text, font=("Helvetica", 12), bg="white", fg="black").pack(anchor="w",
                                                                                                     padx=20)
    def run(self):
        self.login()

# Create a GUI class object
if __name__ == "__main__":
    # This part assumes you have the necessary setup code
    pass