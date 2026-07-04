import socket
import pickle
import rsa 

class Network:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # self.server = "10.11.250.207"
        self.server = "localhost"
        self.port = 5555
        self.addr = (self.server, self.port)
        self.connect()


    def connect(self):
        try:
            self.client.connect(self.addr)
            # return self.client.recv(2048).decode()
        except:
            print("Unable to connect to server")

    def send(self, data, receive = False, encrypt = False, decrypt = False, enc_key = None, dec_key = None) :
        # print("sending:",data)
        if encrypt : 
            # print("data:",data)
            data = rsa.encrypt(data.encode(), enc_key)
        else : 
            data = data.encode()
        try:
            self.client.send(data)
            if receive : 
                received_data = self.client.recv(1)
                if decrypt : 
                    received_data = rsa.decrypt(received_data, dec_key).decode()
                return received_data
            else : 
                return None
        except socket.error as e:
            print(e)
    
    def recv(self) : 
        # receive with timeout 
        try :
            return self.client.recv(2048).decode()
        except socket.timeout as e :
            return None