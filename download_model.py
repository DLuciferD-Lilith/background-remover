"""Downloads the BiRefNet-lite model (224 MB) and checks its SHA-256."""
import hashlib, os, sys, urllib.request

URL = "https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx"
SHA256 = "5600024376f572a557870a5eb0afb1e5961636bef4e1e22132025467d0f03333"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "birefnet_lite.onnx")

def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

if os.path.isfile(OUT) and sha(OUT) == SHA256:
    sys.exit("Model is already here.")
tmp = OUT + ".part"
print("Downloading", URL)
urllib.request.urlretrieve(URL, tmp)
if sha(tmp) != SHA256:
    os.remove(tmp)
    sys.exit("Checksum mismatch: the file was not kept.")
os.replace(tmp, OUT)
print("OK:", OUT)
