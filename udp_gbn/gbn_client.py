import socket
import struct
import os
import random

# --- 參數設定 ---
SERVER_IP = '127.0.0.1'
PORT = 12000
MSS = 1024
CLIENT_DIR = './client_dir/'
LOSS_RATE = 0.15  # 15% 模擬掉包

if not os.path.exists(CLIENT_DIR):
    os.makedirs(CLIENT_DIR)

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # 輸入檔名
    usr_in = input("Enter filename to download(eg. test_6.jpg): ")
    if not usr_in:
        print("no input, End.")
        return

    filename = usr_in.strip() # 去除前後多餘的空白
    print(f"向 Server 請求下載 {filename}...")
    
    # 發送請求給 Server
    req_pkt = struct.pack('!II', 0, 0) + filename.encode() # 先Seq、Ack=0，主要目的傳檔名，需encode
    sock.sendto(req_pkt, (SERVER_IP, PORT))
    
    # GBN 接收端變數
    expected_seqnum = 0
    file_path = os.path.join(CLIENT_DIR, filename)
    
    with open(file_path, 'wb') as f:
        while True:
            # 接收 UDP 封包 from server
            packet, server_addr = sock.recvfrom(2048)
            
            ### 隨機掉包
            if random.random() < LOSS_RATE: # 隨機給出 0.0-1.0 的浮點數，< 0.15表示15%了
                drop_seq, _ = struct.unpack('!II', packet[:8])
                print(f" [Loss] Packet Dropped.   (Seq: {drop_seq})")
                continue # 跳過，不存檔也不回傳 ACK

            # 正常解析 8 Bytes 標頭 與 Payload
            seq_num, _ = struct.unpack('!II', packet[:8])
            payload = packet[8:]
            
            # 判斷是否為 期望的封包
            if seq_num == expected_seqnum:
                print(f" [Rcvd] Packet arrived.   (Seq: {seq_num}, Payload: {len(payload)} bytes)")
                f.write(payload)
                expected_seqnum += len(payload) # 更新期待的下一個 seqnum
                
                # 回傳 ACK: Ack # 填入 expected_seqnum
                ack_pkt = struct.pack('!II', 0, expected_seqnum)
                sock.sendto(ack_pkt, server_addr)
                
                # 判斷是否為最後一個封包
                if len(payload) < MSS:
                    print("\n   檔案下載完成！")
                    break
            else:
                # 收到亂序封包
                print(f" [Out Of Order] Expected {expected_seqnum} but got Seq {seq_num}. Resending ACK {expected_seqnum}")
                # 再次回傳上一次成功接收的期待序號
                ack_pkt = struct.pack('!II', 0, expected_seqnum)
                sock.sendto(ack_pkt, server_addr)

    sock.close()

if __name__ == "__main__":
    main()