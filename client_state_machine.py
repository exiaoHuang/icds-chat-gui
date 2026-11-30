from chat_utils import *
import json
# import RSAsecure_utils as RSA
from cipher_util import *
from rsa_cipher import *
class ClientSM:
    def __init__(self, s):
        self.state = S_OFFLINE
        self.peer = ''
        self.me = ''
        self.out_msg = ''
        self.s = s
        # public_key,private_key=RSA.generate_keys(2048)#set keysize to be 2048
        private_key_pem, public_key_pem = CipherUtil.generate_keys()
        public_key = public_key_pem.decode()
        private_key = private_key_pem.decode()
        self.my_public_key = public_key
        self.private_key=private_key
        self.peer_public_keys = {}
        self.my_cipher = RSACipher()
        self.my_cipher.load_private_key(private_key_pem)

    

    def set_state(self, state):
        self.state = state

    def get_state(self):
        return self.state

    def set_myname(self, name):
        self.me = name

    def get_myname(self):
        return self.me

    def connect_to(self, peer):
        msg = json.dumps({"action":"connect", "target":peer,'public_key':self.my_public_key})
        mysend(self.s, msg)
        response = json.loads(myrecv(self.s))
        if response["status"] == "success":
            self.peer = peer
            self.to_name = peer
            self.out_msg += 'You are connected with '+ self.peer + '\n'
            return (True)
        elif response["status"] == "busy":
            self.out_msg += 'User is busy. Please try again later\n'
        elif response["status"] == "self":
            self.out_msg += 'Cannot talk to yourself (sick)\n'
        else:
            self.out_msg += 'User is not online, try again later\n'
        return(False)

    def disconnect(self):
        msg = json.dumps({"action":"disconnect"})
        mysend(self.s, msg)
        self.out_msg += 'You are disconnected from ' + self.peer + '\n'
        self.peer = ''

    def proc(self, my_msg, peer_msg):
        self.out_msg = ''
#==============================================================================
# Once logged in, do a few things: get peer listing, connect, search
# And, of course, if you are so bored, just go
# This is event handling instate "S_LOGGEDIN"
#==============================================================================
        if self.state == S_LOGGEDIN:
            # todo: can't deal with multiple lines yet
            if len(my_msg) > 0:

                if my_msg == 'q':
                    self.out_msg += 'See you next time!\n'
                    self.state = S_OFFLINE

                elif my_msg == 'time':
                    mysend(self.s, json.dumps({"action":"time"}))
                    time_in = json.loads(myrecv(self.s))["results"]
                    self.out_msg += "Time is: " + time_in

                elif my_msg == 'who':
                    mysend(self.s, json.dumps({"action":"list"}))
                    logged_in = json.loads(myrecv(self.s))["results"]
                    self.out_msg += 'Here are all the users in the system:\n'
                    self.out_msg += logged_in

                elif my_msg[0] == 'c':
                    peer = my_msg[1:]
                    peer = peer.strip()
                    if self.connect_to(peer) == True:
                        self.state = S_CHATTING
                        self.out_msg += 'Connect to ' + peer + '. Chat away!\n\n'
                        self.out_msg += '-----------------------------------\n'
                    else:
                        self.out_msg += 'Connection unsuccessful\n'

                elif my_msg[0] == '?':
                    term = my_msg[1:].strip()
                    mysend(self.s, json.dumps({"action":"search", "target":term}))
                    search_rslt = json.loads(myrecv(self.s))["results"].strip()
                    if (len(search_rslt)) > 0:
                        self.out_msg += search_rslt + '\n\n'
                    else:
                        self.out_msg += '\'' + term + '\'' + ' not found\n\n'

                elif my_msg[0] == 'p' and my_msg[1:].isdigit():
                    poem_idx = my_msg[1:].strip()
                    mysend(self.s, json.dumps({"action":"poem", "target":poem_idx}))
                    poem = json.loads(myrecv(self.s))["results"]
                    # print(poem)
                    if (len(poem) > 0):
                        self.out_msg += poem + '\n\n'
                    else:
                        self.out_msg += 'Sonnet ' + poem_idx + ' not found\n\n'

                else:
                    self.out_msg += menu

            if len(peer_msg) > 0:
                peer_msg = json.loads(peer_msg)
                if peer_msg["action"] == "connect":
                    try:
                      
                        self.to_name=peer_msg["from"]
                        self.peer_public_keys[self.to_name]=peer_msg["public_key"]
                        msg2 = json.dumps({"action":"exchange_key", "target":self.to_name, "my_public_key": self.my_public_key})
                        mysend(self.s, msg2)
                        self.to_name=peer_msg["from"]
                        self.peer_public_keys[self.to_name]=peer_msg["public_key"]
                        self.peer = peer_msg["from"]
                        self.out_msg += 'Request from ' + self.peer + '\n'
                        self.out_msg += 'You are connected with ' + self.peer
                        self.out_msg += '. Chat away!\n\n'
                        self.out_msg += '------------------------------------\n'
                        self.state = S_CHATTING 
                    except KeyError:
                        pass
              
                
                   
                if peer_msg["action"] == "connect":
                   print(self.peer_public_keys)
                    
#==============================================================================
# Start chatting, 'bye' for quit
# This is event handling instate "S_CHATTING"
#==============================================================================
        elif self.state == S_CHATTING:
                
            if len(peer_msg) > 0:    # peer's stuff, coming in
                peer_msg = json.loads(peer_msg)
                if peer_msg["action"] == "connect":
                    self.out_msg += "(" + peer_msg["from"] + " joined)\n"
                elif peer_msg["action"]=="exchange_key":
                    self.to_name=peer_msg["from"]
                    self.peer_public_keys[self.to_name]=peer_msg["public_key"]
                   
                elif peer_msg["action"] == "disconnect":
                    self.peer_public_keys.pop(self.to_name, None)
                    self.state = S_LOGGEDIN
                elif peer_msg["action"] == "exchange":
                    peer_encrypted_msg = peer_msg["encrypted_msg"]
                    cipher = RSACipher()
                    cipher.load_private_key(str.encode(self.private_key))
                    decrypted_msg=cipher.decrypt(peer_encrypted_msg)
                    self.out_msg += peer_msg["from"] + decrypted_msg + "\n"


            if my_msg and self.state == S_CHATTING:     # my stuff going out
                if my_msg == "bye":
                    self.disconnect()
                    self.peer_public_keys.pop(self.to_name, None)
                    self.state = S_LOGGEDIN
                    return self.out_msg + menu
                peer_public_key = self.peer_public_keys.get(self.to_name)
                if peer_public_key is None:
                    return self.out_msg + "Waiting for the other user's connection. Try again shortly.\n"

                cipher = RSACipher()
                cipher.load_public_key(str.encode(peer_public_key))
                if len(my_msg.encode("utf-8")) > 190:
                    return self.out_msg + "Message is too long. Enter up to 190 UTF-8 bytes.\n"
                encrypted_msg = cipher.encrypt(my_msg)
                mysend(self.s, json.dumps({"action":"exchange", "from":"[" + self.me + "]", "message":my_msg, "encrypted_msg": encrypted_msg}))
                self.out_msg += f"[{self.me}] {my_msg}\n"
                
            # Display the menu again
            if self.state == S_LOGGEDIN:
                self.out_msg += menu
#==============================================================================
# invalid state
#==============================================================================
        else:
            self.out_msg += 'How did you wind up here??\n'
            print_state(self.state)

        return self.out_msg
