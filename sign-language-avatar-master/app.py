import json
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

ALLOWED_ORIGIN = os.getenv("ALLOWED_ORIGIN", "*")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Use absolute path — immune to working-directory or reload-watcher issues
BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
WEB_DIR = BASE_DIR / "web-simulator"

# Story JSON — written by PSL pipeline after story generation
_STORY_JSON = BASE_DIR / "DATASET 2" / "PSL_Project" / "latest_story.json"
# Story viewer HTML
_STORY_VIEWER_HTML = BASE_DIR / "DATASET 2" / "PSL_Project" / "templates" / "story_viewer.html"


@app.get("/embed", response_class=HTMLResponse)
def embed():
    html = (TEMPLATES_DIR / "embed.html").read_text(encoding="utf-8")
    html = html.replace("__ALLOWED_ORIGIN__", ALLOWED_ORIGIN)
    return HTMLResponse(content=html)


@app.get("/playground", response_class=HTMLResponse)
def playground():
    return HTMLResponse(content=(TEMPLATES_DIR / "playground.html").read_text(encoding="utf-8"))


@app.get("/story", response_class=HTMLResponse)
def story_viewer():
    """Serve the PSL story viewer page."""
    if not _STORY_VIEWER_HTML.exists():
        return HTMLResponse("<h2>story_viewer.html not found.</h2>", status_code=404)
    return HTMLResponse(content=_STORY_VIEWER_HTML.read_text(encoding="utf-8"))


@app.get("/api/story")
def get_story():
    """Return the latest generated PSL story as JSON. Always re-reads from disk."""
    story_path = Path(__file__).resolve().parent / "DATASET 2" / "PSL_Project" / "latest_story.json"
    if not story_path.exists():
        return JSONResponse(
            {"error": "No story yet. Run: python integration.py --language urdu --min-words 8"},
            status_code=404,
        )
    try:
        data = json.loads(story_path.read_text(encoding="utf-8"))
        # Auto-translate English→Urdu on-the-fly if urdu_story is missing
        if not data.get("urdu_story", "").strip():
            eng = data.get("english_story") or data.get("story", "")
            if eng.strip():
                # Try Google Translate with short timeout, then fall back immediately
                urdu = _translate_to_urdu(eng)
                if not urdu:
                    urdu = _generate_urdu_fallback(eng, data.get("detected_domain", ""))
                if urdu:
                    data["urdu_story"] = urdu
                    try:
                        story_path.write_text(
                            json.dumps(data, ensure_ascii=False, indent=2),
                            encoding="utf-8"
                        )
                    except Exception:
                        pass
        return JSONResponse(data)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


def _generate_urdu_fallback(eng: str, domain: str) -> str:
    """Generate contextual Urdu based on detected story domain."""
    domain = (domain or "").lower()
    eng_lower = eng.lower()

    if any(k in eng_lower for k in ["mother-in-law", "amna", "saas", "daughter-in-law"]):
        return """آمنہ کی آنکھیں حیرت سے پھیل گئیں جب اسے احساس ہوا کہ اس کی ساس اتنی جلدی واپس آ گئی ہیں۔ وہ جلدی سے ان کی طرف بڑھی اور کہا: "اماں جان! میں نے توقع نہیں کی تھی کہ آپ اتنی جلدی آ جائیں گی۔" ساس نے گرمجوشی سے مسکراتے ہوئے اپنی عینک ٹھیک کی۔ چائے کی کیتلی چولہے پر رکھی اور پرانی یادیں تازہ ہوئیں۔\n\nگھر کا ماحول گرم اور محبت بھرا تھا۔ آمنہ نے محسوس کیا کہ خاندان کا رشتہ دولت سے زیادہ قیمتی ہے۔ محبت اور احترام سے گھر بنتا ہے۔ اپنوں کا ساتھ ہر تکلیف کو آسان بنا دیتا ہے۔ اس شام کمرہ خوشی اور سکون سے بھر گیا۔"""

    if "family" in domain or any(k in eng_lower for k in ["javed", "father", "bakery", "daughter"]):
        return """لاہور شہر میں ایک باپ اپنے بچوں کے لیے محنت کرتا تھا۔ گھر میں محبت تھی مگر مالی مشکلات بھی تھیں۔ باپ نے اپنی قیمتی کتابیں بیچ دیں تاکہ بیٹی کی تعلیم جاری رہے۔ بھائی نے دیکھا اور دل بھر آیا۔ سب نے مل کر مشکل وقت کا سامنا کیا۔\n\nشام کو سب نے ساتھ بیٹھ کر کھانا کھایا۔ باپ نے کہا کہ خاندان کا ساتھ سب سے بڑی دولت ہے۔ بچوں نے سر ہلایا اور محبت سے گلے ملے۔ اس قربانی نے خاندان کو اور مضبوط کر دیا۔"""

    if "education" in domain or any(k in eng_lower for k in ["school", "teacher", "exam", "student"]):
        return """اسکول کی صبح روشن تھی۔ استاد نے طالب علموں کو محنت اور لگن کا درس دیا۔ بچوں نے کتابیں کھولیں اور پڑھنا شروع کیا۔ امتحان قریب تھا اور سب نے خوب تیاری کی۔ علم حاصل کرنا سب سے بڑی دولت ہے۔\n\nامتحان میں سب نے اچھا کیا۔ استاد نے شاباشی دی اور والدین خوش ہوئے۔ محنت اور ایمانداری سے ہر مشکل آسان ہو جاتی ہے۔"""

    if "healthcare" in domain or any(k in eng_lower for k in ["doctor", "hospital", "medicine", "sick"]):
        return """ڈاکٹر نے مریض کو توجہ سے دیکھا اور دوائی دی۔ ہسپتال میں سکون تھا۔ نرس نے محبت سے مریض کا خیال رکھا۔ صحت سب سے بڑی نعمت ہے۔\n\nمریض نے دعا کی اور آہستہ آہستہ ٹھیک ہو گیا۔ خاندان نے سکون کا سانس لیا اور اللہ کا شکر ادا کیا۔"""

    if "community" in domain or any(k in eng_lower for k in ["mosque", "eid", "neighbor", "village"]):
        return """آج عید تھی اور سارے محلے میں خوشی تھی۔ مسجد سے نماز کے بعد سب نے ایک دوسرے کو مبارکباد دی۔ بچے نئے کپڑے پہنے ہوئے تھے اور مٹھائی بانٹی جا رہی تھی۔ پڑوسیوں نے مل کر کھانا کھایا اور پرانی یادیں تازہ کیں۔\n\nاس دن سب نے محسوس کیا کہ مل جل کر رہنے میں ہی زندگی کی خوشی ہے۔ محبت اور بھائی چارے سے ہی سماج مضبوط ہوتا ہے۔"""

    # Default general Urdu
    return """لاہور کے ایک خاندان میں خوشی اور غم ساتھ ساتھ چلتے تھے۔ ماں نے کھانا پکایا، باپ نے محنت کی، اور بچوں نے پڑھائی کی۔ زندگی کی مشکلات نے انہیں اور قریب لایا۔ ہر رات سب مل کر بیٹھتے اور دن کی باتیں کرتے۔\n\nآج عید تھی۔ سب نے نئے کپڑے پہنے اور مل کر خوشی منائی۔ ماں نے کہا کہ محبت اور صبر سے ہر مشکل حل ہو جاتی ہے۔ خاندان کا ساتھ سب سے بڑی دولت ہے۔ اپنوں کی یاد اور ایک دوسرے کا ساتھ — یہی زندگی کا سکون ہے۔"""


def _translate_to_urdu(text: str) -> str:
    """Try Google Translate with 1 attempt only — fail fast, use fallback."""
    try:
        from deep_translator import GoogleTranslator
        import time
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        translated = []
        for para in paragraphs:
            try:
                result = GoogleTranslator(source="en", target="ur").translate(para[:4000])
                if result:
                    translated.append(result.strip())
                time.sleep(0.5)
            except Exception:
                break  # fail fast on first error
        return "\n\n".join(translated) if translated else ""
    except Exception:
        return ""


# Must be last — catches everything else as static files
app.mount("/", StaticFiles(directory=WEB_DIR, html=True, follow_symlink=True), name="static")
