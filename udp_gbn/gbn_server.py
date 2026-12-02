import socket
import struct
import os
import time

# --- 參數設定 ---
HOST = '127.0.0.1'
PORT = 12000
MSS = 1024
N = 5             # Window Size
TIMEOUT = 1.1     # Timeout Interval (秒)
SERVER_DIR = './server_dir/'

if not os.path.exists(SERVER_DIR):
    os.makedirs(SERVER_DIR)

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) # DGRAM:Datagram   # UDP
    sock.bind((HOST, PORT))
    print(f"GBN Server(Sender) started on Port: {PORT}, Window Size={N}, Timeout={TIMEOUT}s")

    while True:
        # 等待客戶端發起請求 (含有檔名的 UDP pkt)
        packet, client_addr = sock.recvfrom(2048)
        header = packet[:8]           # 前 8 bytes: 標頭
        filename_bytes = packet[8:]   # 第 8 byte 以後: 資料(檔名)

        seq, ack = struct.unpack('!II', header) # header part拆成seq與ack
        # 字串需解碼
        filename = filename_bytes.decode()
        
        file_path = os.path.join(SERVER_DIR, filename)
        if not os.path.exists(file_path):
            print(f"Cannot find file: {filename}")
            continue
            
        print(f"Receive request from {client_addr}, ready for transfer: {filename}")

        # 將檔案切塊，計算 Byte-based seqnum
        chunks = [] # 空List
        with open(file_path, 'rb') as f:
            seq_num = 0
            while True:
                data = f.read(MSS) # data 讀取 MSS bytes大小的Binary資料
                if not data: # 沒有資料:結束讀取
                    break

                chunks.append((seq_num, data)) # 序號和內容包裝成tuple 並放入chunks
                seq_num += len(data) # 更新seq_num 

        total_chunks = len(chunks) # 總共被切成幾個封包

        # GBN Window 變數
        base_idx = 0       # 視窗的起點index
        next_seq_idx = 0   # 下一個要發送的封包index
        
        # 設定 Timeout
        sock.settimeout(TIMEOUT)

        # GBN 發送
        while base_idx < total_chunks: # 未送完
            # window有空間
            while next_seq_idx < base_idx + N and next_seq_idx < total_chunks:
                current_seq, payload = chunks[next_seq_idx] ###(seq_num, data)
                # 打包 8 Bytes 標頭 (!II) + Payload
                sndpkt = struct.pack('!II', current_seq, 0) + payload
                sock.sendto(sndpkt, client_addr)
                print(f"[Send] Seq: {current_seq}, Payload: {len(payload)} bytes")
                next_seq_idx += 1 # 下一包

            # 等待 ACK #####
            try:
                ack_packet, _ = sock.recvfrom(2048)
                _, ack_num = struct.unpack('!II', ack_packet[:8])
                print(f"  [ACK rcvd] Cumulative ACK Received: {ack_num-len(payload)}")
                
                # Cumulative ACK
                # 收到的 ack_num 大於 base 的 seq，代表前面的都收到了 #####
                new_base = base_idx
                for i in range(base_idx, next_seq_idx):
                    if ack_num > chunks[i][0]:
                        new_base = i + 1
                
                # 推進視窗
                base_idx = new_base

            except socket.timeout: # Timeout
                print(f"\n [Timeout] {TIMEOUT}秒未收到 ACK！")
                print(f" [Go-Back-N] 從 Seq {chunks[base_idx][0]} 重新發送視窗內的封包\n") # chunks: ###(seq_num, data)
                # 將 next_seq_idx 拉回 base_idx，重新傳送整個視窗
                next_seq_idx = base_idx

        # 當前傳送結束，關閉 timeout
        sock.settimeout(None)
        print(f"{filename} 傳送成功。等待下一個請求...\n")

if __name__ == "__main__":
    main()