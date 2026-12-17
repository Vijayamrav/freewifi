"""
generate_qr.py
--------------
Generates prank_qr_code.png pointing to the live Vercel URL.

Usage:
    py -3 generate_qr.py
"""

import sys
import os

try:
    import qrcode
except ImportError:
    print("Run:  pip install qrcode[pil] pillow")
    sys.exit(1)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VERCEL_URL = "https://freewifi-vercel-site.vercel.app"

output = os.path.join(SCRIPT_DIR, "prank_qr_code.png")

qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=12,
    border=4,
)
qr.add_data(VERCEL_URL)
qr.make(fit=True)
img = qr.make_image(fill_color="black", back_color="white")
img.save(output)

print(f"QR code saved -> {output}")
print(f"Points to     -> {VERCEL_URL}")
print("Open prank_qr_code.png and show it to your victim 😈")
