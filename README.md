# Bhasha-Verify

## Multilingual Voice-Guided Verification Platform for Digital Banking



Bhasha-Verify is a voice-based verification platform designed to support multilingual digital banking authentication. It combines speech recognition, speaker verification, and audio anti-spoofing to provide multiple layers of voice-based security.



## 1. Key Features



- **Multilingual Speech Recognition:** Converts spoken audio into text using the Gnani Prisma API.

- **Voice Enrollment:** Registers a user's voice using ECAPA-TDNN speaker embeddings.

- **Voice Verification:** Compares a recorded voice against an enrolled speaker profile using cosine similarity.

- **Audio Anti-Spoofing:** Uses the AASIST model to classify audio as genuine or potentially spoofed.

- **Multilingual Support:** Supports English, Hindi, and Kannada.



## 2. Technology Stack



**Frontend**

- React

- Vite

- Tailwind CSS

- JavaScript



**Backend**

- Python

- FastAPI

- SQLite

- Gnani Prisma Speech Recognition API

- SpeechBrain ECAPA-TDNN

- AASIST

- ONNX Runtime

- FFmpeg



## 3. Project Structure

Bhasha-Verify/
├── backend/
│   ├── anti_spoofing/
│   ├── services/
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── package-lock.json
├── README.md
└── .gitignore



## 4. Prerequisites



- Python 3.11

- Node.js and npm

- FFmpeg

- Gnani API key

## 5. Backend Setup

Open PowerShell in the project root directory.

### Create a Python 3.11 virtual environment

```powershell
py -3.11 -m venv backend\.venv-voice
```

### Activate the environment

```powershell
.\backend\.venv-voice\Scripts\Activate.ps1
```

### Install backend dependencies

First, install all dependencies except PyTorch and TorchAudio:

```powershell
Get-Content .\backend\requirements.txt |
Where-Object { $_ -notmatch '^(torch|torchaudio)==' } |
Set-Content "$env:TEMP\bhasha-requirements.txt"

python -m pip install -r "$env:TEMP\bhasha-requirements.txt"
```

Next, install the CPU versions of PyTorch and TorchAudio:

```powershell
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0+cpu torchaudio==2.11.1+cpu
```

This installation uses CPU-based PyTorch and does not require an NVIDIA GPU.


## 6. Frontend Setup

Open a new PowerShell terminal in the project root directory.

Navigate to the frontend folder:

```powershell
cd frontend
```

Install the frontend dependencies:

```powershell
npm ci
```

Start the frontend development server:

```powershell
npm run dev
```

Open the application in your browser:

`http://localhost:5173`





## 7. Main Application Operations



1. **Speech Recognition:** Records speech and converts it into text.

2. **Voice Enrollment:** Registers a user's voice profile.

3. **Voice Verification:** Compares a new voice recording with the enrolled speaker profile.

4. **Anti-Spoofing:** Analyses audio to identify potentially spoofed recordings.



## 8. Model Evaluation



The project contains evaluation scripts and sample audio datasets for testing voice verification and anti-spoofing performance.



Evaluation results are experimental and depend on the size, diversity, and quality of the test dataset. They should not be interpreted as proof of production-level banking security.



## 9. Security Notes



- Never share or commit the actual Gnani API key.

- Keep `backend/.env` private.

- Do not distribute virtual environments or unnecessary temporary files.

- Speaker similarity and anti-spoofing predictions should not be treated as standalone production banking authentication.



## 10. License



Academic project. Contact the project authors for reuse or distribution permissions.
