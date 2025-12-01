from textual_serve.server import Server

host = '127.0.0.1'
port = 8085

print(f'Hosting program on http://{host}:{port}')

server = Server("python main.py", host=host, port=port)
server.serve()
