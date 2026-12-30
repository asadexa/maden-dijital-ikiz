"""Modal bağlantısını ve A10 kartını sınar: modal run bulut/baglanti.py"""
import modal

app = modal.App("maden-ikiz-test")


@app.function(gpu="A10", timeout=120)
def kart():
    import subprocess
    return subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()


@app.local_entrypoint()
def main():
    print("KART:", kart.remote())
