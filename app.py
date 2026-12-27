import os
import subprocess
import tempfile
from flask import Flask, request, Response, jsonify
from gtts import gTTS

app = Flask(__name__)

@app.route("/", methods=["GET"])
def health():
    return "TTS Server Hazir", 200

@app.route("/tts", methods=["POST"])
def tts():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or request.form.get("text") or request.get_data(as_text=True) or "").strip()

    if not text:
        return jsonify({"error": "text bos"}), 400

    with tempfile.TemporaryDirectory() as tmpdir:
        mp3_path = os.path.join(tmpdir, "out.mp3")
        wav_path = os.path.join(tmpdir, "out.wav")

        gTTS(text=text, lang="tr").save(mp3_path)

        subprocess.run([
            "ffmpeg", "-y", "-i", mp3_path,
            "-ar", "16000", "-ac", "1", "-acodec", "pcm_s16le",
            wav_path
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        with open(wav_path, "rb") as f:
            wav_bytes = f.read()

    return Response(wav_bytes, mimetype="audio/wav")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
