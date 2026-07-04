import numpy as np
import pygame 
from network import Network
import time
import rsa 
import sys 

width = 500
height = 500
rows = 20 


rgb_colors = {
    "red" : (255, 0, 0),
    "green" : (0, 255, 0),
    "blue" : (0, 0, 255),
    "yellow" : (255, 255, 0),
    "orange" : (255, 165, 0),
} 
rgb_colors_list = list(rgb_colors.values())

client_public_key, client_private_key = rsa.newkeys(1024)
server_public_key = None 
DELIMITER = "::DELIMIT::"

def drawGrid(w, surface):
    global rows
    sizeBtwn = w // rows

    x = 0
    y = 0
    for l in range(rows):
        x = x + sizeBtwn
        y = y +sizeBtwn

        pygame.draw.line(surface, (255,255,255), (x, 0),(x,w))
        pygame.draw.line(surface, (255,255,255), (0, y),(w,y))

def drawThings(surface, positions, color = None, eye = False):
    global width, rgb_colors_list
    dis = width // rows
    if color is None : 
        color = (np.random.randint(0, 255), np.random.randint(0, 255), np.random.randint(0, 255))
    for pos_id, pos in enumerate(positions):
        i, j = pos

        pygame.draw.rect(surface, color , (i*dis+1,j*dis+1,dis-2,dis-2))
        if eye and pos_id == 0:
            centre = dis//2
            radius = 3
            circleMiddle = (i*dis+centre-radius,j*dis+8)
            circleMiddle2 = (i*dis + dis -radius*2, j*dis+8)
            pygame.draw.circle(surface, (0,0,0), circleMiddle, radius)
            pygame.draw.circle(surface, (0,0,0), circleMiddle2, radius)

def draw(surface, players, snacks):
    global rgb_colors_list

    surface.fill((0,0,0))
    drawGrid(width, surface)
    for i, player in enumerate(players) : 
        color = rgb_colors_list[i % len(rgb_colors_list)]
        drawThings(surface, player, color = color, eye = True) 
    drawThings(surface, snacks, (0, 255, 0))
    pygame.display.update()


def print_chat(messages) : 
    for message in messages :
        user_id, message = message
        print(f"User {user_id} says: {message}")


def main():
    global server_public_key
    
    win = pygame.display.set_mode((width,height))
    
    n = Network()

    flag = True

    # send client public key to server and receive server public key
    client_public_key_data = client_public_key.save_pkcs1()
    n.client.send(client_public_key_data)

    server_public_key_data = n.client.recv(2000)
    server_public_key = rsa.PublicKey.load_pkcs1(server_public_key_data)


    
    
    while flag:
        
        snacks, players, messages = [], [], []
        events = pygame.event.get()
        pos = None 
        num = None 
        if len(events) > 0 :
            for event in events : 
                if event.type == pygame.QUIT:
                    flag = False
                    num = n.send(f"control{DELIMITER}quit", receive=True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
                    pygame.quit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        num = n.send(f"control{DELIMITER}left", receive = True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
                    elif event.key == pygame.K_RIGHT:
                        num = n.send(f"control{DELIMITER}right", receive = True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
                    elif event.key == pygame.K_UP:
                        num = n.send(f"control{DELIMITER}up", receive = True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
                    elif event.key == pygame.K_DOWN:
                        num = n.send(f"control{DELIMITER}down", receive = True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
                    elif event.key == pygame.K_SPACE:
                        num = n.send(f"control{DELIMITER}reset", receive = True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)

                    elif event.key == pygame.K_w:
                        message = "message" + DELIMITER + "congratulations"
                        num = n.send(message, receive=True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
                    elif event.key == pygame.K_q:
                        message = "message" + DELIMITER + "good game"
                        num = n.send(message, receive=True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)

                    elif event.key == pygame.K_e:
                        message = "message" + DELIMITER + "Who is there?"
                        num = n.send(message, receive=True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)

        else : 
            num = n.send(f"control{DELIMITER}get", receive = True, encrypt = True, decrypt = False, enc_key = server_public_key, dec_key = client_private_key)
            
        if num is not None : 
            decoded_num = num.decode() 
            
            num = int(decoded_num) 

            if num == 1 : 
                
                game_state = n.client.recv(1000).decode()
                raw_messages = []
            else :
                encrypted_message = n.client.recv(1000)
                raw_messages = rsa.decrypt(encrypted_message, client_private_key).decode()
                raw_messages = raw_messages.split("**")
                game_state = n.client.recv(1000).decode()


            # print("game state:", game_state)
            
            raw_players, raw_snacks = [], [] 
            if "|" in game_state :
                raw_players = game_state.split("|")[0].split("**")
                raw_snacks = game_state.split("|")[1].split("**")
            
            

            if len(raw_players) == 0 :
                pass 
            else : 
                for raw_player in raw_players :
                    raw_positions = raw_player.split("*")
                    if len(raw_positions) == 0 :
                        continue
                    
                    positions = []
                    for raw_position in raw_positions :
                        if raw_position == "" :
                            continue
                        nums = raw_position.split(')')[0].split('(')[1].split(',')
                        positions.append((int(nums[0]), int(nums[1])))
                    players.append(positions)


            if len(raw_snacks) == 0 :
                pass
            else : 
                for i in range(len(raw_snacks)) :
                    nums = raw_snacks[i].split(')')[0].split('(')[1].split(',')
                    snacks.append((int(nums[0]), int(nums[1])))
            
            if len(raw_messages) == 0 :
                pass
            else : 

                for raw_message in raw_messages :
                    if raw_message == '' :
                        continue
                    user, message = raw_message.split("*")
                    messages.append((user, message)) 

        try : 
            print_chat(messages) 
            draw(win, players, snacks)
        except Exception as e :
            print(e)
            pass
    

if __name__ == "__main__":
    main()