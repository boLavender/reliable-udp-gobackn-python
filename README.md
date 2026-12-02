# Reliable UDP (Go-Back-N) & TCP Socket Programming in Python

From-scratch Python `socket` implementations exploring transport-layer mechanics:
1. **Reliable File Transfer over UDP (`udp_gbn/`)**: Implements **Go-Back-N (GBN)** ARQ with byte-based sequence numbers, sliding window (`N = 5`), cumulative ACKs, timeout retransmission (`1.1s`), and receiver-side simulated packet loss (`15%`).
2. **TCP Client-Server (`tcp/`)**: Stateful `SOCK_STREAM` interactive arithmetic server with input validation and graceful connection teardown.

## UDP Go-Back-N Packet Structure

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
*(Packed in network byte order via `struct.pack('!II', seq, ack)`.)*

## Quick Start

### 1. UDP Go-Back-N File Transfer
Place any sample file inside `udp_gbn/server_dir/` (e.g., `sample.jpg`), then open two terminals:

```bash
# Terminal 1 — GBN Sender (Server)
cd udp_gbn
python gbn_server.py

# Terminal 2 — GBN Receiver (Client with 15% simulated packet loss)
cd udp_gbn
python gbn_client.py
```

### 2. TCP Socket Server & Client
```bash
# Terminal 1
python tcp/tcp_server.py

# Terminal 2
python tcp/tcp_client.py
```
