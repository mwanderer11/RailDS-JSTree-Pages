import socket

def discover_moxa():
    devices = []

    # Create a UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.bind(('0.0.0.0', 4800))  # Bind to all interfaces on port 4800
    sock.settimeout(5)  # Set a timeout for receiving responses

    # send a broadcast message
    # discovery data is 8 bytes in length and is the most basic example of the moxa protocol
    message = b"\x01\x00\x00\x08\x00\x00\x00\x00"
    address = ("255.255.255.255", 4800) # all devices on local subnet

    #sock.sendto(message, ('<broadcast>', 4800))
    sock.sendto(message, address)

    print("Broadcast message sent to discover Moxa devices.")
    try:
        while True:
            data, addr = sock.recvfrom(1024)
            print (f"Response from {addr}: {data}")
            devices.append(addr[0])
    except socket.error as e:
        print(f"Socket error: {e}")
        pass

    sock.close()
    return devices

def connect_to_device(ip):
    # check if this should be a tcp or a udp connection
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(3)
    
    try:
        sock.connect((ip, 22))
        print(f"Connected to device at {ip}")
        # send a ping 
        sock.sendall(bytes("hello", encoding='utf-8'))
        data = sock.recv(1024)
        if data:
            # connection succeeded
            print(f"Received from {ip}: {data}")
            return True
        else:
            # close the unsuccessful connection
            sock.close()
            return False
    except socket.error as e:
        print(f"Failed to connect to device at {ip}: {e}")
        sock.close()
        return False

devices = discover_moxa()

print(devices)

connect = connect_to_device("192.168.4.127")

print(connect)