import socket
import json

hostname = "example.com"
ips = socket.gethostbyname_ex(hostname)

output = {
	"hostname": ips[0],
	"aliases": ips[1],
	"addresses": ips[2],
}

print(json.dumps(output))