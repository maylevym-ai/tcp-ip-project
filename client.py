# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 12:09:56 2025

@author: Shir Ran Funt
"""

import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox

class ChatApp:
    def __init__(self):
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # GUI Layout
        self.root = tk.Tk()
        self.root.title("TCP Chat - Bonus Version")

        self.chat_display = scrolledtext.ScrolledText(self.root, width=50, height=20, state='disabled')
        self.chat_display.pack(padx=10, pady=10)

        self.input_field = tk.Entry(self.root, width=40)
        self.input_field.pack(side=tk.LEFT, padx=10, pady=10)
        self.input_field.bind("<Return>", lambda e: self.send_message())

        self.send_btn = tk.Button(self.root, text="Send", command=self.send_message)
        self.send_btn.pack(side=tk.RIGHT, padx=10)

        self.connect_to_server()

    def connect_to_server(self):
        """Initializes connection and handles the logic for joining a chat."""
        try:
            self.client_socket.connect(('127.0.0.1', 65432))
            
            name = simpledialog.askstring("Login", "Enter your username:")
            if not name: self.root.destroy()
            self.client_socket.send(name.encode('utf-8'))
            
            # Server asks for target name
            response = self.client_socket.recv(1024).decode('utf-8')
            if response == "ENTER_TARGET_NAME":
                target = simpledialog.askstring("Matchmaking", "Who do you want to chat with?")
                self.client_socket.send(target.encode('utf-8'))
            
            # Start a background thread to receive messages without freezing the UI
            threading.Thread(target=self.receive_loop, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Server connection failed: {e}")
            self.root.destroy()

    def send_message(self):
        """Sends message to server and updates local UI."""
        msg = self.input_field.get()
        if msg:
            try:
                self.client_socket.send(msg.encode('utf-8'))
                self.update_ui(f"You: {msg}")
                self.input_field.delete(0, tk.END)
            except:
                self.update_ui("[SYSTEM] Failed to send.")

    def receive_loop(self):
        """Listens for data from the server."""
        while True:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message: break
                self.update_ui(message)
            except: break

    def update_ui(self, msg):
        """Thread-safe update of the text area."""
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, msg + "\n")
        self.chat_display.config(state='disabled')
        self.chat_display.yview(tk.END)

if __name__ == "__main__":
    app = ChatApp()
    app.root.mainloop()