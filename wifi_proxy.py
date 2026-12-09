import socket, threading, select

def handle(client):
    try:
        req = client.recv(4096)
        if not req:
            client.close()
            return
        first_line = req.split(b"\r\n")[0].decode()
        method, url, _ = first_line.split()
        if method == "CONNECT":
            host, port = url.split(":")
            remote = socket.create_connection((host, int(port)), timeout=10)
            client.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        else:
            host = url.split("//")[1].split("/")[0]
            port = 80
            if ":" in host:
                host, port = host.split(":")
            remote = socket.create_connection((host, int(port)), timeout=10)
            remote.sendall(req)
        while True:
            r, _, _ = select.select([client, remote], [], [], 30)
            if not r:
                break
            for s in r:
                data = s.recv(8192)
                if not data:
                    return
                (remote if s is client else client).sendall(data)
    except Exception:
        pass
    finally:
        client.close()

server = socket.socket()
server.bind(("0.0.0.0", 8888))
server.listen(50)
print("Wi-Fi Proxy ჩართულია პორტზე 8888! (არ დახურო ეს ფანჯარა)")
while True:
    c, _ = server.accept()
    threading.Thread(target=handle, args=(c,), daemon=True).start()
