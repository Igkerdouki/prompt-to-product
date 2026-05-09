# PromptToProduct - Project Context

## What is this?
A web app that converts text prompts into 3D models ready for manufacturing.

## Architecture
```
Frontend (HTML/Three.js) → Backend (Rust/Axum) → Tripo3D API → 3D Model (GLB)
```

## Why Rust?
- Type safety - errors caught at compile time
- Native performance
- Easier to verify AI-generated code
- Strong typing makes maintenance reliable

## Key files
- `backend/src/main.rs` - Axum routes & handlers
- `backend/src/tripo.rs` - Tripo3D API client (typed)
- `backend/src/error.rs` - Error types
- `frontend/index.html` - Three.js 3D viewer
- `research/JOURNAL.md` - Development log
- `research/benchmark.py` - Test prompts
- `research/prompts/prompt_templates.json` - Prompt iterations

## Development loop
1. Write prompts
2. Run benchmark.py to test them
3. Evaluate quality with evaluate_quality.py
4. Improve prompts based on scores
5. Repeat

## Running locally
```bash
# Backend (Rust)
cd backend
cargo run

# Frontend
cd frontend
python3 -m http.server 3000
```

## API key
Tripo3D API key goes in `backend/.env`:
```
TRIPO_API_KEY=tsk_your_key_here
```

Free tier: 300 credits/month (~10 generations)
