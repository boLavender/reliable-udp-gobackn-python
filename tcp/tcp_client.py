import socket

HOST = '127.0.0.1'
PORT = 12000

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # clientSocket
s.connect((HOST, PORT)) # 主動發起連線
print('Connected.')
print('Input format: "number,number", 輸入 "exit" 離開.')

while True:
    outdata = input('輸入兩個數字：') # input字串存入outdata
    
    # 檢查是否為空輸入
    if not outdata.strip():
        print("err: 輸入不可為空。")
        continue

    # 傳送資料(to server)
    s.send(outdata.encode())

    if outdata.lower() == 'exit':
        break
    
    # 接收 Server 回傳（可能是結果，也可能是 Server 端偵測到的錯誤訊息）
    indata = s.recv(1024).decode()
    print('Server 回應：' + indata)

s.close() # 關閉連線 (發送 FIN)
print('Connection closed.')



