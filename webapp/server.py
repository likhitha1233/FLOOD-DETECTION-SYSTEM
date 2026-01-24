from http.server import HTTPServer, SimpleHTTPRequestHandler
import os
import webbrowser
import threading

def run_server(port=8000):
    # Get the directory of the current script
    web_dir = os.path.join(os.path.dirname(__file__), '.')
    os.chdir(web_dir)
    
    # Set up the server
    server_address = ('', port)
    httpd = HTTPServer(server_address, SimpleHTTPRequestHandler)
    
    # Print server info
    print(f"Server started at http://localhost:{port}")
    print("Press Ctrl+C to stop the server")
    
    # Open the browser automatically
    def open_browser():
        webbrowser.open_new(f'http://localhost:{port}/index.html')
    
    # Start the server and open browser
    threading.Timer(1, open_browser).start()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down the server...")
        httpd.server_close()

if __name__ == '__main__':
    run_server()
