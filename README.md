# New Payment Page – Supernova prototype

Interactive prototype of the Supernova payment screen (iPhone 16, 393 × 852 pt), with a control panel for themes, header type, plan card styles, copy and microanimations.

## Pages

- `payment-lavender.html` – the main prototype (lavender payment screen + control panel)
- `wireframe-iphone16.html` – the section wireframe with heights
- `index.html` – the earlier dark-theme prototype

## Run it

```bash
python3 server.py
```

Then open http://localhost:5179/payment-lavender.html

`server.py` serves the pages and proxies Nova's voice (Cartesia TTS) at `POST /api/tts`.
For the voice, create a `.env.local` file next to `server.py` containing:

```
CARTESIA_API_KEY=your_key_here
```

`.env.local` is git-ignored and must never be committed. Everything except Nova's voice works without it.
