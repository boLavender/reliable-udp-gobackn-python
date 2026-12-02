import socket
import os
import struct

# 設定常數
CLIENT_DIR = './client_dir/'

HOST = '127.0.0.1'
PORT = 12000
MAGIC_NUMBER = 0x4D46 # 代表 ‘M’ and ‘F’ in ASCII.
BUFFER_SIZE = 4096

# 獲取資料函數定義***
def recv_all(socket, count):
    buf = b''  # b:binary，初始化一個空的 位元組串 (bytes)
    while count > 0:
        # 每次 recv 最多不超過 4096
        recv_bytes = min(count, BUFFER_SIZE)
        newbuf = socket.recv(recv_bytes)
        if not newbuf: return None   # if 回傳空資料
        
        buf += newbuf # 加進總緩衝區
        count -= len(newbuf) # 減去該次收到的長度
    return buf


# 檢查client_dir目錄是否已建立
if not os.path.exists(CLIENT_DIR):
    os.makedirs(CLIENT_DIR)

# main
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # clientSocket //建立一個IPv4的TCP連線
s.connect((HOST, PORT))  # 主動發起連線 //IP 和 Port 包成tuple，跟一個 Process 做連線
print(f"已連線至伺服器 {HOST}:{PORT}")

while True:
    user_input = input("請輸入指令 (ls, get <filename>, quit): ").split()
    if not user_input: continue # if 輸入為空

    cmd_type = user_input[0].lower()

    if cmd_type == 'ls':
        # 傳送 List 請求
        header = struct.pack('!HBI', MAGIC_NUMBER, 0x01, 0) ## (magic, Command: 0x01, Payload Length: 0)
        s.send(header)
        
        # 接收 7 bytes header
        resp_header = recv_all(s, 7)
        magic, cmd, length = struct.unpack('!HBI', resp_header) #length:payload length
        
        # 接收 data (檔案列表的字串)
        payload = recv_all(s, length)
        print("Server 檔案列表:\n" + payload.decode()) # str需decode

    elif cmd_type == 'get':
        if len(user_input) < 2:
            print("後面要指定下載檔名。ex: get test_6.jpg")
            continue
        
        filename = user_input[1]
        en_fname = filename.encode() # 字串需encode
        
        # 傳送 Get 請求
        header = struct.pack('!HBI', MAGIC_NUMBER, 0x02, len(en_fname)) ## (magic, Command: 0x02, Payload: 檔名字串 [的長度])
        s.send(header + en_fname) # //傳二進位資料 # header + data
        
        # 接收header
        resp_header = recv_all(s, 7)
        magic, cmd, length = struct.unpack('!HBI', resp_header) # test圖的資料總長
        
        if length > 0:
            file_path = os.path.join(CLIENT_DIR, filename)
            # 以二進位模式('wb') 開啟
            with open(file_path, 'wb') as f: ###
                file_data = recv_all(s, length)
                f.write(file_data) # 寫進目標位置
            print(f"檔案 {filename} 下載成功！")
        else:
            print("伺服器回應：找不到該檔案。")

    elif cmd_type == 'quit':
        # 傳送 Quit 請求
        header = struct.pack('!HBI', MAGIC_NUMBER, 0x03, 0) # (Command: 0x03)
        s.send(header)
        break

s.close()
print("連線已關閉。")
