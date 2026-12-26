"""Local web server for the Jalrekha AI Lab; standard library only."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, random, sys, csv
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from tinygen.ngram import NGramModel, clean_corpus, generate
from tinygen.metrics import distinct_n
from tinygen.fact_check import load_facts, check_announcement
from tinygen.announcement_writer import generate_grounded_announcement
from tinygen.word_limits import limit_words

TRAIN = clean_corpus((ROOT / "data" / "announcements_train.txt").read_text(encoding="utf-8").splitlines())
MODEL = NGramModel(n=3, k=0.01).fit(TRAIN)
FACTS = load_facts(ROOT / "data" / "timetable_facts.csv")
with (ROOT / "data" / "timetable_facts.csv").open(encoding="utf-8", newline="") as fh:
    TIMETABLE = list(csv.DictReader(fh))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json({
                "status": "ok", "model": "trigram", "n": 3, "k": 0.01,
                "training_lines": len(TRAIN), "vocab_size": len(MODEL.vocab),
                "writer_modes": ["grounded", "ngram"]
            })
        if path == "/api/metrics":
            with (ROOT / "results" / "generation_metrics.csv").open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            with (ROOT / "results" / "perplexity.csv").open(encoding="utf-8") as f:
                perplexity = list(csv.DictReader(f))
            return self.send_json({"rows": rows, "perplexity": perplexity})
        if path == "/":
            self.path = "/ui/index.html"
        return super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/generate":
            return self.send_json({"error": "not found"}, 404)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 10000:
                return self.send_json({"error": "request too large"}, 413)
            data = json.loads(self.rfile.read(size) or b"{}")
            prompt = str(data.get("prompt", "")).strip()
            mode = data.get("mode", "grounded")
            max_words = max(10, min(100, int(data.get("max_words", 35))))

            if mode == "grounded":
                result = generate_grounded_announcement(
                    prompt, TIMETABLE, random.Random(), max_words=max_words
                )
                verdict = check_announcement(result["text"].lower(), FACTS)
                return self.send_json({
                    **result,
                    "unique_words": len(set(w.lower().strip(".,!?") for w in result["text"].split())),
                    "repeat_share": round(1 - len(set(w.lower().strip(".,!?") for w in result["text"].split())) / max(1, result["word_count"]), 4),
                    "fact_check": verdict,
                    "mode": "grounded",
                    "warning": "Departure details are selected from the supplied synthetic timetable. This is not live operational data; verify the current service before use."
                })

            if mode != "ngram":
                return self.send_json({"error": "Unsupported writer mode."}, 400)

            method = data.get("method", "temperature")
            temp = max(0.1, min(3, float(data.get("temperature", 0.8))))
            top_k = max(1, min(50, int(data.get("top_k", 5))))
            top_p = max(0.01, min(1, float(data.get("top_p", 0.9))))
            mapping = {
                "greedy": {"strategy": "greedy"},
                "temperature": {"strategy": "sample", "temperature": temp},
                "topk": {"strategy": "sample", "top_k": top_k},
                "topp": {"strategy": "sample", "top_p": top_p},
            }
            if method not in mapping:
                return self.send_json({"error": "unsupported decoding method"}, 400)
            line = generate(MODEL, random.Random(), max_len=max_words, prompt=prompt.lower(), **mapping[method])
            # max_len in the N-gram generator counts newly generated tokens, not
            # the words already present in the prompt. Enforce the UI's stated
            # maximum against the final rendered output as a separate safeguard.
            line = limit_words(line, max_words)
            line = line[:1].upper() + line[1:] if line else line
            words = line.split()
            unique = len(set(w.lower().strip(".,!?") for w in words))
            verdict = check_announcement(line.lower(), FACTS)
            return self.send_json({
                "text": line, "word_count": len(words), "unique_words": unique,
                "repeat_share": round(1 - unique / max(1, len(words)), 4),
                "fact_check": verdict, "mode": "ngram",
                "warning": "Experimental statistical output. It may be incoherent or factually wrong; verify every claim against the timetable."
            })
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            return self.send_json({"error": str(exc)}, 400)


if __name__ == "__main__":
    print("Jalrekha AI Lab: http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
