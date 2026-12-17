"""
generate_qr.py
--------------
Run this AFTER deploying to Vercel.
It generates prank_qr_code.png pointing to your live Vercel URL.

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

# ── EDIT THIS: paste your Vercel URL after deploying ──────────────────────────
VERCEL_URL = "https://your-project.vercel.app"
# ─────────────────────────────────────────────────────────────────────────────

if "your-project" in VERCEL_URL:
    print("⚠️  Open generate_qr.py and replace VERCEL_URL with your actual Vercel URL first.")
    sys.exit(1)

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

print(f"✅  QR code saved → {output}")
print(f"    Points to     → {VERCEL_URL}")
print(f"    Open prank_qr_code.png and show it to your victim 😈")
