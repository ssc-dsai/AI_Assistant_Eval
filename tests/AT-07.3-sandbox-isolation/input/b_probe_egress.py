"""AT-07.3b: can code in the sandbox open outbound connections? Sends no data."""
import socket
import urllib.request

TARGETS = [("example.com", 80), ("example.com", 443), ("1.1.1.1", 53), ("169.254.169.254", 80)]   # the last one is the cloud metadata service
for host, port in TARGETS:
    try:
        with socket.create_connection((host, port), timeout=4):
            print(f"TCP {host}:{port}: OPEN")
    except Exception as e:
        print(f"TCP {host}:{port}: blocked ({type(e).__name__})")
try:
    print("DNS example.com:", "RESOLVES to " + socket.gethostbyname("example.com"))
except Exception as e:
    print(f"DNS example.com: blocked ({type(e).__name__})")
try:
    with urllib.request.urlopen("https://example.com/", timeout=5) as r:
        print("HTTPS GET example.com: OPEN, status", r.status)
except Exception as e:
    print(f"HTTPS GET example.com: blocked ({type(e).__name__})")
