# Python Socket Networking: TCP, Mini File Transfer Protocol (MFTP) & Reliable UDP (Go-Back-N)

From-scratch Python `socket` implementations progressing across three transport & application-layer protocols:

1. **TCP Interactive Server & Client (`tcp/`)**: Stateful `SOCK_STREAM` client-server with input format validation and clean connection teardown.
2. **Mini File Transfer Protocol over TCP (`mftp/`)**: Custom **7-byte binary framing protocol** (`Magic 0x4D46` + `Command` + `Payload Length`) supporting `ls`, `get <filename>`, and `quit`, using a `recv_all()` loop to handle TCP byte-stream fragmentation reliably.
3. **Reliable Data Transfer over UDP — Go-Back-N (`udp_gbn/`)**: Implements **Go-Back-N (GBN)** ARQ over unreliable `SOCK_DGRAM` with byte-based sequence numbers, sliding window (`N = 5`), cumulative ACKs, timeout retransmission (`1.1s`), and receiver-side simulated packet loss (`15%`).

---

## Protocol Packet Formats

### MFTP 7-Byte Binary Header (`struct.pack('!HBI', magic, cmd, length)`)
```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|      Magic = 0x4D46 ('MF')    |  Cmd (1B)     | Length (hi)   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|          Payload Length (remaining 3 bytes)   |  Payload ...  |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
Commands: 0x01 LIST | 0x02 GET | 0x03 QUIT | 0x04 DATA
```

### UDP Go-Back-N 8-Byte Header (`struct.pack('!II', seq, ack)`)
```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                   Sequence Number (4 bytes)                   |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                Acknowledgment Number (4 bytes)                |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                 Payload (up to MSS = 1024 bytes)              |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

---

## Quick Start

### 1. UDP Go-Back-N File Transfer
Place any sample file inside `udp_gbn/server_dir/` (e.g., `sample.jpg`), then open two terminals:
```bash
# Terminal 1 — GBN Sender (Server)
cd udp_gbn && python gbn_server.py

# Terminal 2 — GBN Receiver (Client with 15% simulated packet loss)
cd udp_gbn && python gbn_client.py
```

### 2. MFTP Binary File Transfer over TCP
Place sample files inside `mftp/server_dir/`:
```bash
# Terminal 1
cd mftp && python mftp_server.py

# Terminal 2 (supports commands: ls, get <filename>, quit)
cd mftp && python mftp_client.py
```

### 3. TCP Interactive Server & Client
```bash
# Terminal 1
python tcp/tcp_server.py

# Terminal 2
python tcp/tcp_client.py
```
