# PSL Sign Language Avatar — Project Documentation

## Overview

This project is a Pakistani Sign Language (PSL) storytelling system with a 3D avatar that performs hand gestures for every word in a generated story. It combines an AI-powered story generation pipeline with a real-time signing avatar rendered in the browser.

---

## Architecture

```
Webcam / Manual Input
        │
        ▼
PSL Recognition Model (CNN)
        │
        ▼
Word Buffer (8–10 words collected)
        │
        ▼
Agentic RAG Pipeline (LangGraph + FAISS + Gemini/Qwen2.5)
        │
        ▼
Story Generation (English + Urdu + Roman Urdu)
        │
        ▼
latest_story.json
        │
        ▼
FastAPI Server (app.py)
        │
        ├──► /            → Main avatar UI (index.html)
        ├──► /story       → PSL Story Viewer (story_viewer.html)
        ├──► /api/story   → JSON story data
        └──► /playground  → SiGML editor
```

---

## Tech Stack

### Backend
| Component | Technology |
|-----------|------------|
| Web server | FastAPI (Python) |
| Story generation | LangGraph agentic pipeline |
| LLM | Google Gemini API / Qwen2.5-1.5B (QLoRA fine-tuned) |
| Retrieval | FAISS vector store + sentence-transformers |
| PSL recognition | Custom CNN model (MediaPipe landmarks) |
| Translation | deep-translator (Google Translate API) |
| PDF generation | FPDF2 |

### Frontend
| Component | Technology |
|-----------|------------|
| Avatar engine | CWASA (CWA Signing Avatars) — `allcsa.js` |
| Avatar rendering | WebGL (via Emscripten-compiled C++ engine) |
| Sign format | HamNoSys SiGML (XML-based gesture notation) |
| UI framework | Vanilla HTML/CSS/JS (no framework) |
| Avatar models | `.jar` files (anna, marc, francoise, etc.) |

---

## How the Avatar Works

### 1. The CWASA Engine

The avatar is powered by **CWASA** (CWA Signing Avatars), a 3D sign language rendering engine originally developed at the University of East Anglia. The engine is bundled as `allcsa.js` — a 5.6MB JavaScript file compiled from C++ using Emscripten.

The engine:
- Loads a 3D avatar model (`.jar` file containing skeleton + skin mesh)
- Accepts SiGML (Signing Gesture Markup Language) as input
- Converts HamNoSys notation → animation frames via the animgen pipeline
- Renders the avatar using WebGL at 30 FPS

### 2. SiGML Format

SiGML is an XML-based language for describing sign language gestures. This project uses **HamNoSys-based SiGML** (`hns_sign` elements):

```xml
<sigml>
  <hns_sign gloss="happy">
    <hamnosys_nonmanual></hamnosys_nonmanual>
    <hamnosys_manual>
      <hamflathand/>        <!-- Hand shape: flat hand -->
      <hamextfingeru/>      <!-- Extension direction: fingers up -->
      <hampalml/>           <!-- Palm orientation: palm left -->
      <hamshouldertop/>     <!-- Location: shoulder top -->
      <hamshake/>           <!-- Movement: shake -->
    </hamnosys_manual>
  </hns_sign>
</sigml>
```

**Critical grammar rules (discovered from CWASA parser):**
1. Order MUST be: `shape → extfidir → palm → location → [hamsymmlr] → movement`
2. `hamsymmlr` (both hands / symmetric) MUST come **BEFORE** the hand shape if used
3. `hamextfingero` (fingers outward) is **not supported** — causes `MissingTokenException`
4. Location must be `hamshouldertop` for shoulder-level signs
5. For two-handed signs: `<hamsymmlr/><shape/><extfidir/><palm/><location/><movement/>`

### 3. Two-Handed Signs

To make the avatar use both hands, the `hamsymmlr` (symmetry left-right) element must be placed **first** in the `hamnosys_manual` section. This follows the HamNoSys grammar's `sign2 = symmoperator initialconfig2 movement` rule:

```xml
<hamnosys_manual>
  <hamsymmlr/>          <!-- FIRST: symmetry operator -->
  <hamflathand/>        <!-- shape -->
  <hamextfingeru/>      <!-- extension direction -->
  <hampalmu/>           <!-- palm orientation -->
  <hamshouldertop/>     <!-- location -->
  <hammoveu/><hamsmallmod/>  <!-- movement -->
</hamnosys_manual>
```

### 4. Sign Generation Pipeline

Signs are generated at three levels:

**Level 1 — Pre-generated `.sigml` files** (`web-simulator/sigml/`)
- 935+ files for English and Urdu words
- Each file is a valid HamNoSys SiGML document
- Served as static files by FastAPI

**Level 2 — Semantic inline dictionary** (`const W` and `const UW` in story_viewer.html)
- 154 English words with hand-crafted meaningful gestures
- 224 Urdu/story-specific words with semantic gestures
- Each word has a unique gesture — no two different words share the same sign
- Used directly by `CWASA.playSiGMLText()` for instant playback

**Level 3 — Hash-deterministic fallback** (`autoSign()`)
- For any word not in the dictionary
- Uses djb2 hash to deterministically select: shape + extension + palm + location + movement
- 50% of words get two-handed signs (based on hash bit 0x100)
- Guarantees every word gets a gesture, no exceptions

### 5. Story-to-Signs Pipeline

```
Story text (English or Urdu)
        │
        ▼
Tokenize (split on whitespace/punctuation)
        │
        ▼
For each token:
  1. Check UW dict (Urdu semantic lookup)  ← most specific
  2. Check W dict  (English semantic lookup)
  3. Call autoSign() (hash-deterministic fallback)
        │
        ▼
Queue of {sigml, label, span_index, language}
        │
        ▼
signNext() → CWASA.playSiGMLText(sigml)
        │
        ▼
CWASA: HamNoSys parser → XSLT transform → animgen → WebGL render
        │
        ▼
Avatar performs gesture
        │
        ▼
animidle event fires → next word
```

### 6. Playback Engine

The story viewer uses an `animidle` hook to chain signs sequentially:

```javascript
CWASA.addHook('animidle', () => {
  // Avatar finished current sign
  currentIndex++;
  signNext();  // play next word
});
```

A safety timer (350ms minimum, 5000ms maximum) ensures:
- Failed parses don't stall the queue
- Every word gets visible display time even if parse fails

---

## Urdu Story Display

The system supports three languages in the story viewer:
- **اردو** — Urdu script (right-to-left, Nastaliq font)
- **English** — Original English story
- **Roman Urdu** — Urdu in Latin script

When the active tab is **اردو** and Play is pressed:
1. The Urdu story text is tokenized
2. Each Urdu token is looked up in `UW` (semantic Urdu gesture dict)
3. Unknown words use `autoSign()` with hash-based gestures
4. The avatar signs every word, highlighting each one in the Urdu text as it goes

### Urdu Translation
When `urdu_story` is empty in `latest_story.json`, the server automatically:
1. Tries Google Translate via `deep-translator`
2. Falls back to domain-aware Urdu text based on story keywords (family/education/healthcare/community)

---

## PSL Recognition Pipeline

The PSL recognition model (`DATASET 2/PSL_Project/`) uses:
- **MediaPipe** for hand landmark extraction (21 keypoints per hand)
- **Custom CNN** trained on PSL gesture data
- **Word buffer** that accumulates 8–10 recognized words
- **Agentic RAG** using LangGraph with 3 agents:
  - Agent 1: Retrieve relevant context from FAISS vector store
  - Agent 2: Generate story using Gemini/Qwen2.5
  - Agent 3: Quality validation and retry

### Fine-tuning
The Qwen2.5-1.5B model was fine-tuned using both:
- **LoRA** (BF16, no quantization) — better quality
- **QLoRA** (4-bit NF4 quantization) — lower memory

Results showed LoRA outperformed QLoRA on story coherence metrics.

---

## Directory Structure

```
sign-language-avatar-master/
├── app.py                    # FastAPI server
├── build.py                  # Static site builder (GitHub Pages)
├── generate_sigml.py         # Generates HamNoSys .sigml files
├── web-simulator/
│   ├── index.html            # Main Arabic/Urdu avatar UI
│   ├── avatar.js             # Avatar wrapper (sign/stop/config)
│   ├── avatar.json           # Runtime config
│   ├── dictionary.json       # Word→category mapping (414 words)
│   ├── sigml/                # 935+ .sigml files (English + Urdu)
│   ├── avatars/              # 3D avatar .jar model files
│   │   ├── marc.jar          # Default avatar (male)
│   │   ├── anna.jar
│   │   └── ...
│   └── cwa/
│       ├── allcsa.js         # CWASA engine (5.6MB, WebGL)
│       ├── cwacfg.json       # CWASA configuration
│       └── cwasa.css
├── templates/
│   ├── embed.html            # iframe postMessage endpoint
│   └── playground.html       # SiGML editor/tester
├── data/
│   ├── dictionary.json       # Full word dictionary
│   └── sigml/                # Arabic number .sigml files
└── DATASET 2/
    └── PSL_Project/
        ├── templates/
        │   └── story_viewer.html  # PSL story viewer (main UI)
        ├── integration.py         # Main pipeline orchestrator
        ├── story_engine.py        # Story generation + translation
        ├── pipeline_connector.py  # LangGraph RAG pipeline
        ├── predict.py             # PSL recognition model
        ├── word_buffer.py         # Word accumulation buffer
        ├── latest_story.json      # Current story data
        └── agentic rag/           # RAG knowledge base PDFs
```

---

## Running the Project

### Requirements
```bash
pip install fastapi uvicorn python-dotenv deep-translator fpdf2
```

### Start the server
```bash
python -m uvicorn app:app --reload --port 8000
```

### Access
| URL | Description |
|-----|-------------|
| `http://localhost:8000` | Main avatar UI (word-by-word signing) |
| `http://localhost:8000/story` | PSL Story Viewer (full story + avatar) |
| `http://localhost:8000/playground` | SiGML editor for testing gestures |
| `http://localhost:8000/api/story` | Raw story JSON |

### Generate a new story
```bash
cd "DATASET 2/PSL_Project"
python integration.py --language urdu --min-words 8
```

### Regenerate .sigml files
```bash
python generate_sigml.py
```

---

## Key Technical Decisions

### Why HamNoSys over Gestural SiGML?
HamNoSys SiGML (`hns_sign`) is the input format accepted by CWASA's HtoG pipeline. Gestural SiGML requires the `hamgestural_sign` wrapper and a specific XML structure that the animgen engine processes at a lower level.

### Why not use `hamextfingero`?
The CWASA HamNoSys grammar's `extfidir1` rule only accepts specific directional elements. `hamextfingero` (fingers pointing outward) causes `MissingTokenException` in the ANTLR3-based parser — likely a grammar restriction in this version of CWASA.

### Why inline SiGML vs file URLs?
Both approaches work. The inline `CWASA.playSiGMLText()` is used for the story viewer because:
- No network latency between words
- Urdu words with complex Unicode filenames are URL-encoded cleanly
- Easier to guarantee unique gestures per word

### XSLTProcessor Deprecation
Chrome has deprecated `XSLTProcessor`. The CWASA engine uses XSLT to convert HamNoSys → Gestural SiGML internally. This currently still works but may break in future Chrome versions. The mitigation is to pre-generate Gestural SiGML directly.

---

## Credits

- **CWASA Avatar Engine**: University of East Anglia, School of Computing Sciences
- **HamNoSys**: Hamburg Notation System for Sign Languages, University of Hamburg  
- **PSL Dataset**: Custom collected Pakistani Sign Language gesture data
- **Qwen2.5-1.5B**: Alibaba Cloud (fine-tuned locally with QLoRA/LoRA)
- **Story Generation**: Google Gemini API + local Qwen2.5 fallback
