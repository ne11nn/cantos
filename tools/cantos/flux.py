#!/usr/bin/env python3
"""
Flux image generation tool via NVIDIA NIM API.
Usage: python tools/cantos/flux.py "prompt" output/path.png [--width W] [--height H]
Default aspect ratio: 16:9 (1280x720). --portrait = 768x1360 (9:16).
Both dimensions must be multiples of 16 between 512 and 1568, AND width*height <= 1,062,400 (the API rejects more).
"""

import argparse
import base64
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

INVOKE_URL = "https://ai.api.nvidia.com/v1/genai/black-forest-labs/flux.2-klein-4b"

def load_api_key():
    env_path = Path(__file__).parent.parent.parent / ".env"
    load_dotenv(env_path)
    key = os.getenv("FLUX_IMAGE_GENERATION_API_KEY")
    if not key:
        print("Error: FLUX_IMAGE_GENERATION_API_KEY not found in .env", file=sys.stderr)
        sys.exit(1)
    return key

def generate_image(prompt: str, output_path: str, width: int = 1280, height: int = 720,
                   seed: int = 0, steps: int = 4):
    api_key = load_api_key()

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    payload = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "cfg_scale": 1.0,
        "seed": seed,
        "steps": steps,
    }

    print(f"Generating image: \"{prompt}\"")
    print(f"Dimensions: {width}x{height}")
    print(f"Output: {output_path}")

    response = requests.post(INVOKE_URL, headers=headers, json=payload, timeout=120)

    if response.status_code != 200:
        print(f"Error {response.status_code}: {response.text}", file=sys.stderr)
        sys.exit(1)

    data = response.json()

    # NVIDIA NIM returns artifacts list with base64-encoded image
    artifacts = data.get("artifacts")
    if artifacts and len(artifacts) > 0:
        image_b64 = artifacts[0].get("base64")
    else:
        print(f"Unexpected response format: {data}", file=sys.stderr)
        sys.exit(1)

    if not image_b64:
        print(f"No image data in response: {data}", file=sys.stderr)
        sys.exit(1)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(image_b64))
    print(f"Saved to {out.resolve()}")

def main():
    parser = argparse.ArgumentParser(description="Generate an image with Flux via NVIDIA NIM")
    parser.add_argument("prompt", help="Image generation prompt")
    parser.add_argument("output", help="Output file path (e.g. .tmp/image.png)")
    parser.add_argument("--width", type=int, default=1280, help="Image width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Image height (default: 720)")
    parser.add_argument("--seed", type=int, default=0, help="Seed (default 0; the same prompt+seed is deterministic)")
    parser.add_argument("--steps", type=int, default=4, help="Diffusion steps (default 4)")
    parser.add_argument("--portrait", action="store_true", help="9:16 preset, 768x1360 (the largest 9:16 inside the API's 1,062,400-pixel budget)")
    args = parser.parse_args()

    if args.portrait:
        args.width, args.height = 768, 1360
    generate_image(args.prompt, args.output, args.width, args.height, args.seed, args.steps)

if __name__ == "__main__":
    main()
