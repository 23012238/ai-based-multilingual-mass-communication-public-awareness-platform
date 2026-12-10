import time
import re
from pyngrok import ngrok, conf

def start_tunnels():
    # Set the auth token
    conf.get_default().auth_token = "3IOmOK7kMAgrM5Y4JzU2P5yGKiV_6chRhHnttETMbW3WLk6kc"

    try:
        # Tunnel for Backend
        backend_tunnel = ngrok.connect(8000, bind_tls=True)
        backend_url = backend_tunnel.public_url
        print(f"Backend Tunnel created: {backend_url}")

        # Tunnel for Frontend
        try:
            frontend_tunnel = ngrok.connect(3000, bind_tls=True)
            frontend_url = frontend_tunnel.public_url
            print(f"Frontend Tunnel created: {frontend_url}")
        except Exception as e:
            print(f"Could not create frontend tunnel (Ngrok free tier limit?): {e}")
            frontend_url = "http://localhost:3000"

        # Update .env
        with open('.env', 'r') as f:
            env_content = f.read()

        env_content = re.sub(r'BACKEND_URL=.*', f'BACKEND_URL={backend_url}', env_content)
        env_content = re.sub(r'FRONTEND_URL=.*', f'FRONTEND_URL={frontend_url}', env_content)

        with open('.env', 'w') as f:
            f.write(env_content)

        print(".env updated successfully. Keeping tunnels open...")
        
        while True:
            time.sleep(10)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    start_tunnels()
