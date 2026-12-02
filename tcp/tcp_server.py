import socket

HOST = '127.0.0.1' 
PORT = 12000 # serverPort

# 建立tcp socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # s: serverSocket  # TCP使用SOCK_STREAM
# 綁定 開始監聽
s.bind((HOST, PORT))
s.listen(2)
print(f'Server at {HOST}:{PORT}, wait for connention...')

while True:
    # 接受 client端 連線
    conn, addr = s.accept()
    print('connected by(client address): ' + str(addr))

    while True:
        # 接收資料
        indata = conn.recv(1024).decode()

        if indata.lower() == 'exit': # 結束條件
            break

        # err detect
        if ',' not in indata:
            err_msg = "Error: 需用,分隔兩個數字"
            conn.send(err_msg.encode())
            continue

        # 分割 檢查是否分成兩個數字部分
        nums = indata.split(',')
        if len(nums) == 2 and nums[0].strip().isdigit() and nums[1].strip().isdigit():
            num1 = int(nums[0])
            num2 = int(nums[1])
            result = num1 * num2
            conn.send(str(result).encode()) # 回傳
        else:
            err_msg = "Error: 需輸入純數字格式"
            conn.send(err_msg.encode())

    # 關閉當前客戶端的連線 Socket
    conn.close()
    print('client connention end')
