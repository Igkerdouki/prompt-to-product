# PromptToProduct - Development Journal

## Project Goal
Turn text prompts into 3D models ready for manufacturing. Skip the CAD learning curve.

---

## 2026-05-08 - Project Kickoff

### What we built
- FastAPI backend with Meshy API integration
- Three.js 3D viewer frontend
- Basic prompt → 3D → download flow

### Current architecture
```
User prompt → Backend API → Meshy Text-to-3D → GLB model → Three.js viewer
```

### Next steps
1. Get Meshy API key and test first generation
2. Evaluate output quality
3. Iterate on prompt engineering for better results

---

## Improvement Loop

### Cycle 1: Baseline
- [ ] Test basic prompts (phone stand, cup, keychain)
- [ ] Measure: generation time, quality (1-10), manufacturability
- [ ] Log results in `experiments/`

### Prompt Engineering Strategy
Similar to WildSafe CLIP prompts, we'll iterate on how we describe products:

**Basic prompt:**
```
"a phone stand"
```

**Enhanced prompt:**
```
"a minimalist phone stand with clean edges, suitable for 3D printing,
solid base, 75 degree viewing angle, cable management slot"
```

### Metrics to track
| Metric | Target |
|--------|--------|
| Generation time | < 60 seconds |
| Quality score | > 7/10 |
| Printable (watertight mesh) | Yes |
| User iterations needed | < 3 |

---

## Ideas Backlog
- [ ] Prompt templates for common products
- [ ] Auto-add "3D printable" to prompts
- [ ] Multiple style variations per prompt
- [ ] Price estimation before generation
- [ ] Integration with Shapeways/Hubs for quotes
- [ ] User accounts to save designs
- [ ] Remix/edit existing models

---

## Lessons Learned
(Add as we go)

