import numpy as np
import socket
from _thread import *
import pickle
from snake import SnakeGame
import uuid
import time 
import rsa
import sys 

def concat_messages(client_idx) :
    global all_message_queues
    messages_queue = all_message_queues[client_idx]
    concatenated_messages = ""
    if len(messages_queue) > 0 : 
        for message in messages_queue: 
            user_id, message = message
            concatenated_messages += f"{user_id}*{message}**"
        all_message_queues[client_idx] = set()
    return concatenated_messages


# server = "10.11.250.207"
server = "localhost"
port = 5555
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

counter = 0 
rows = 20 

try:
    s.bind((server, port))
except socket.error as e:
    str(e)

s.listen(2)
# s.settimeout(0.5)
print("Waiting for a connection, Server Started")


game = SnakeGame(rows)

last_move_timestamp = time.time()
interval = 0.2
moves_queue = set()
all_message_queues = [] 
server_public_key, server_private_key = rsa.newkeys(1024)
DELIMITER = "::DELIMIT::"

def threaded_clients(conn, user_id) : 
    global game, server_public_key, server_private_key, all_message_queues

    client_idx = len(all_message_queues)
    all_message_queues.append(set())

    # receive client public key (used to encrypt messages sent to client)
    client_public_key_data = conn.recv(2000)
    client_public_key = rsa.PublicKey.load_pkcs1(client_public_key_data)

    # send server public key (used to encrypt messages sent to server)
    server_public_key_data = rsa.PublicKey.save_pkcs1(server_public_key)
    conn.send(server_public_key_data)


    # clock = pygame.time.Clock()
    while True : 
        data = conn.recv(1024)
        decrypted_data = rsa.decrypt(data, server_private_key).decode()

        concatenated_message = concat_messages(client_idx) 
        # print("Messages:", concatenated_message)
        new_game_state = game.get_state()
        # print("Game state:", new_game_state)
        if len(concatenated_message) > 0 :
            conn.send(str("2").encode())
            encrypted_message = rsa.encrypt(concatenated_message.encode(), client_public_key)
            conn.send(encrypted_message)
        else : 
            conn.send(str("1").encode())
        conn.send(new_game_state.encode())
        move = None 
        
        if not decrypted_data :
            print("Disconnecting because no data")
            break 
        else : 
            
            header, data = decrypted_data.split(DELIMITER)

            if header == "message" :
                # save a copy of the message to send to all clients
                for i in range(len(all_message_queues)) :
                    all_message_queues[i].add((user_id, data)) 

            elif header == 'control': 
                if data == "get" : 
                    pass 
                elif data == "quit" :
                    break
                elif data == "reset" : 
                    game.reset_player(user_id)
                elif data in ["up", "down", "left", "right"] : 
                    move = data
                    moves_queue.add((user_id, move))
                else :
                    print("Invalid data received from client:", data)
            else : 
                print("Invalid header received from client:", header)
            
    game.remove_player(user_id)
    conn.close() 


def game_thread() : 
    global game, moves_queue, game_state 
    while True :
        last_move_timestamp = time.time()
        game.move(moves_queue)
        moves_queue = set()
        while time.time() - last_move_timestamp < interval : 
            time.sleep(0.1) 



rgb_colors = {
    "red" : (255, 0, 0),
    "blue" : (0, 0, 255),
    "yellow" : (255, 255, 0),
    "orange" : (255, 165, 0),
} 
rgb_colors_list = list(rgb_colors.values())

def main() : 
    global counter, game
    start_new_thread(game_thread, ())

    while True : 
        conn, addr = s.accept()
        counter += 1
        print("Connected to:", addr)

        unique_id = str(uuid.uuid4())
        color = rgb_colors_list[counter % len(rgb_colors_list)]
        game.add_player(unique_id, color = color) 

        start_new_thread(threaded_clients, (conn, unique_id))





if __name__ == "__main__" : 
    main()