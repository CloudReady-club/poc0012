import ssl
import socket

def get_certificate(host, port=443):
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE  # 👈 ignore invalid cert

    with socket.create_connection((host, port)) as sock:
        with context.wrap_socket(sock, server_hostname=host) as ssock:
            der = ssock.getpeercert(binary_form=True)
            pem = ssl.DER_cert_to_PEM_cert(der)
            info = ssock.getpeercert(binary_form=False)
            return {"pem": pem, "info": info}

if __name__ == "__main__":
    import sys

    host = sys.argv[1] if len(sys.argv) > 1 else "google.com"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 443

    try:
        cert = get_certificate(host, port=port)
    except Exception as e:
        print(f"Error fetching certificate: {e}")
        raise

    print(cert["pem"])