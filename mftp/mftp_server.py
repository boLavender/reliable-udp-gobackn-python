import socket
import os
import struct

# 設定常數
SERVER_DIR = './server_dir/'

HOST = '127.0.0.1'
PORT = 12000
MAGIC_NUMBER = 0x4D46
BUFFER_SIZE = 4096

# 收資料的函數 定義
def recv_all(sock, count):
    buf = b''
    while count > 0:
        recv_bytes = min(count, BUFFER_SIZE)
        newbuf = sock.recv(recv_bytes)
        if not newbuf: return None

        buf += newbuf
        count -= len(newbuf)
    return buf


# 建立伺服器端資料目錄
if not os.path.exists(SERVER_DIR):
    print("未發現 server_dir.")


# main
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # s: serverSocket
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) ### 允許重新使用位址，避免連線關閉後要等一段時間才能重啟
# Set Socket Option. Socket Option Level: 對socket層級, Socket Option: Reuse Address, 開啟

# 綁定 開始監聽
s.bind((HOST, PORT))
s.listen(1)
print(f"MFTP Server 啟動，監聽埠號 {PORT}...")

while True:
    conn, addr = s.accept() ## 一個 Blocking 動作，持續等待連線，當客戶端完成三向握手，IP 與 Port 存入 addr，建立一個新的socket: conn
    print(f"接受連線:來自 {addr}")

    while True:
        # 讀取 7 bytes header
        header_data = recv_all(conn, 7)
        if not header_data: break
        
        magic, cmd, length = struct.unpack('!HBI', header_data)
        
        # 不同指令動作
        if cmd == 0x01: # List
            # 將所有檔名存成list，再以 \n 拼接成字串
            files = os.listdir(SERVER_DIR)
            payload = "\n".join(files).encode()
            # 回傳
            resp_header = struct.pack('!HBI', MAGIC_NUMBER, 0x04, len(payload)) #  (Command 0x04: Data, 要回傳的檔名字串長度)
            conn.send(resp_header + payload) # header + data

        elif cmd == 0x02: # Get
            # 獲取檔名
            filename = recv_all(conn, length).decode()
            file_path = os.path.join(SERVER_DIR, filename)
            
            if os.path.exists(file_path):
                # 以二進位模式 ('rb') 讀取檔案
                with open(file_path, 'rb') as f:
                    file_data = f.read()
                resp_header = struct.pack('!HBI', MAGIC_NUMBER, 0x04, len(file_data)) # data
                conn.send(resp_header + file_data)
            else:
                # 找不到檔案，回傳header, length = 0
                resp_header = struct.pack('!HBI', MAGIC_NUMBER, 0x04, 0) # data
                conn.send(resp_header)

        elif cmd == 0x03: # Quit
            print("客戶端請求斷開連線")
            break
            
    conn.close()
    print("連線關閉...")