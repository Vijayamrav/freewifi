"""
prank_qr.py
-----------
Generates a QR code that, when scanned, shows a funny prank webpage.

Requirements:
    pip install qrcode[pil] pillow

Usage:
    1. Place your prank image as  prank.jpg  in the same folder, OR
       run without it and a placeholder will be generated automatically.

    2. python prank_qr.py

    3. Open  prank_qr_code.png  and show it to your victim.
       Anyone on the same Wi-Fi who scans it will see the prank page.

    4. Press Ctrl+C to stop the server.
"""

import http.server
import threading
import socket
import os
import sys
import io

# ── dependency check ──────────────────────────────────────────────────────────
try:
    import qrcode
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Missing dependencies. Run:  pip install qrcode[pil] pillow")
    sys.exit(1)

# ── config ────────────────────────────────────────────────────────────────────
PORT            = 8080
IMAGE_FILENAME  = "prank.jpg"
QR_FILENAME     = "prank_qr_code.png"
SCRIPT_DIR      = os.path.dirname(os.path.abspath(__file__))
IMAGE_PATH      = os.path.join(SCRIPT_DIR, IMAGE_FILENAME)
QR_PATH         = os.path.join(SCRIPT_DIR, QR_FILENAME)

# ── HTML served to the scanner ────────────────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="te">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Free WiFi</title>
  <style>
    * { margin:0; padding:0; box-sizing:border-box; }
    body {
      background: #000;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      font-family: Arial, sans-serif;
      padding: 20px;
    }
    img {
      max-width: 92vw;
      max-height: 70vh;
      border-radius: 10px;
    }
    p {
      color: #ffffff;
      font-size: clamp(1.2rem, 5vw, 2rem);
      margin-top: 28px;
      text-align: center;
      font-weight: bold;
    }
  </style>
</head>
<body>
  <img src="/prank.jpg" alt="😂">
  <p>recharge chesuko ra puka 😂</p>
</body>
</html>""".encode("utf-8")


# ── fallback image generator ──────────────────────────────────────────────────
def create_fallback_image(path: str) -> None:
    """Create a bright 'GOTCHA!' image if no prank.jpg is provided."""
    img = Image.new("RGB", (600, 500), color=(20, 20, 20))
    draw = ImageDraw.Draw(img)

    # background gradient stripes
    for i in range(0, 500, 20):
        col = (30 + i // 5, 10, 10)
        draw.rectangle([(0, i), (600, i + 10)], fill=col)

    # big emoji-style face drawn with circles
    # face
    draw.ellipse([(150, 60), (450, 360)], fill=(255, 200, 50), outline=(220, 160, 20), width=5)
    # eyes
    draw.ellipse([(220, 150), (270, 200)], fill=(30, 30, 30))
    draw.ellipse([(330, 150), (380, 200)], fill=(30, 30, 30))
    # eye shine
    draw.ellipse([(232, 158), (248, 174)], fill=(255, 255, 255))
    draw.ellipse([(342, 158), (358, 174)], fill=(255, 255, 255))
    # big grin
    draw.arc([(200, 220), (400, 340)], start=10, end=170, fill=(30, 30, 30), width=8)

    # middle finger hand (simple)
    draw.rectangle([(270, 340), (330, 440)], fill=(255, 200, 50), outline=(220, 160, 20), width=3)
    draw.ellipse([(275, 300), (325, 360)], fill=(255, 200, 50), outline=(220, 160, 20), width=3)

    # text
    try:
        font_big  = ImageFont.truetype("arial.ttf", 42)
        font_small = ImageFont.truetype("arial.ttf", 26)
    except OSError:
        font_big  = ImageFont.load_default()
        font_small = font_big

    draw.text((300, 455), "YOU GOT PRANKED!", font=font_big,  fill=(255, 50, 50),  anchor="mm")
    draw.text((300, 490), "No free WiFi here  :)",   font=font_small, fill=(255, 220, 0), anchor="mm")

    img.save(path, "JPEG", quality=92)
    print(f"  Generated placeholder prank image → {path}")


# ── HTTP handler ──────────────────────────────────────────────────────────────
class PrankHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"  📱  Hit from {self.address_string()} | {args[0]}")

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(HTML)))
            self.end_headers()
            self.wfile.write(HTML)

        elif self.path == "/prank.jpg":
            if not os.path.exists(IMAGE_PATH):
                self.send_error(404, "Image not found")
                return
            with open(IMAGE_PATH, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        else:
            self.send_error(404)


# ── helpers ───────────────────────────────────────────────────────────────────
def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def generate_qr(url: str, output: str) -> None:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output)


# ── main ──────────────────────────────────────────────────────────────────────
def main():
    # Ensure prank image exists
    if not os.path.exists(IMAGE_PATH):
        print(f"\n  prank.jpg not found — generating a placeholder image...")
        create_fallback_image(IMAGE_PATH)
    else:
        print(f"\n  Using existing prank image: {IMAGE_PATH}")

    local_ip = get_local_ip()
    url      = f"http://{local_ip}:{PORT}"

    # Start HTTP server
    server = http.server.HTTPServer(("0.0.0.0", PORT), PrankHandler)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    # Generate QR code
    generate_qr(url, QR_PATH)

    banner = "═" * 56
    print(f"\n{banner}")
    print("   🦍  PRANK QR CODE READY  🦍")
    print(banner)
    print(f"   Server  :  {url}")
    print(f"   QR code :  {QR_PATH}")
    print(banner)
    print("   Steps:")
    print("   1. Open  prank_qr_code.png  (it's in this folder)")
    print("   2. Show or print it — label it 'Free WiFi' 😈")
    print("   3. When someone scans it on the same network...")
    print("      ...SURPRISE! 😂")
    print("   4. Press Ctrl+C to stop the server.")
    print(f"{banner}\n")

    try:
        threading.Event().wait()          # sleep forever
    except KeyboardInterrupt:
        print("\n👋  Server stopped. Prank session over.")
        server.shutdown()


if __name__ == "__main__":
    main()
