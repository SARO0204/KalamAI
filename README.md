# 🌿 KalamAI — Hybrid Crop Doctor (Online + Offline)

## Overview

KalamAI is a practical, farmer-first agricultural assistant that combines Gemini AI online with automatic offline fallbacks for low-network Indian farms. It brings together local PlantDoc ONNX and OpenCV vision, acoustic DSP, and offline resource-optimization math.

## The Problem

- Farm apps can fail when connectivity is unreliable.
- Photo-only diagnosis can miss pest activity and water scarcity.
- Technical jargon can make agricultural advice hard to use.

## 4-in-1 Field Suite

- 📸 **Crop Doctor (Vision):** Check crop images with Gemini AI or local PlantDoc ONNX and OpenCV analysis.
- 🎙️ **Pest Sound Check (Acoustics):** Analyze field audio with Gemini or offline DSP, filtering non-farm sounds.
- 💧 **Water & Yield Optimizer:** Compare plots and allocate limited water using offline resource-allocation math.
- 🗣️ **Farmer Q&A & Logs:** Get practical answers and review field scans in English, Tamil, or Hindi, with audio read-aloud.

## Tech Stack

Streamlit · Google Gemini (`gemini-3.5-flash-lite`, `gemini-3.8-flash`) · PlantDoc ONNX · OpenCV · Acoustic DSP · SQLite

## Run Locally

1. Clone the repository and enter the project:
   ```bash
   git clone https://github.com/SARO0204/KalamAI.git
   cd KalamAI
   ```
2. Install the dependencies (optionally create and activate a virtual environment first):
   ```bash
   pip install -r requirements.txt
   ```
3. For Gemini-powered online analysis, create `.streamlit/secrets.toml`:
   ```toml
   GEMINI_API_KEY = "your-gemini-api-key"
   ```
   KalamAI can use its offline fallbacks when Gemini credentials or connectivity are unavailable.
4. Start the app:
   ```bash
   streamlit run app.py
   ```
