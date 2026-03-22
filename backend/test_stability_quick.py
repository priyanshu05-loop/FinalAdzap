import httpx, os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv("STABILITY_API_KEY")
print("KEY:", key[:20] + "...")
resp = httpx.post(
    "https://api.stability.ai/v2beta/stable-image/generate/core",
    headers={"Authorization": f"Bearer {key}", "Accept": "image/*"},
    files={"prompt": (None, "premium sneaker ad poster"), "output_format": (None, "png"), "aspect_ratio": (None, "1:1")},
    timeout=45,
)
print("STATUS:", resp.status_code)
if resp.status_code == 200:
    with open("test_quick.png", "wb") as f:
        f.write(resp.content)
    print("Image saved!")
else:
    print("RESP:", resp.text[:600])
