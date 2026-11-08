
import asyncio
from pathlib import Path

import edge_tts


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "voice_samples" / "spoof"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# SYNTHETIC SPEECH SAMPLES
# --------------------------------------------------

samples = [
    {
        "filename": "synthetic_01_en_female.mp3",
        "voice": "en-IN-NeerjaNeural",
        "text": "Welcome to Bhasha Verify. Please listen carefully to the verification instructions."
    },
    {
        "filename": "synthetic_02_en_male.mp3",
        "voice": "en-IN-PrabhatNeural",
        "text": "Your voice verification process is starting. Please speak clearly and naturally."
    },
    {
        "filename": "synthetic_03_en_expressive.mp3",
        "voice": "en-IN-NeerjaExpressiveNeural",
        "text": "For your security, please complete the following voice verification challenge."
    },
    {
        "filename": "synthetic_04_hi_female.mp3",
        "voice": "hi-IN-SwaraNeural",
        "text": "कृपया अपनी आवाज़ में दिए गए वाक्य को स्पष्ट रूप से बोलें।"
    },
    {
        "filename": "synthetic_05_hi_male.mp3",
        "voice": "hi-IN-MadhurNeural",
        "text": "आपकी आवाज़ की पहचान की प्रक्रिया शुरू हो रही है।"
    },
    {
        "filename": "synthetic_06_kn_female.mp3",
        "voice": "kn-IN-SapnaNeural",
        "text": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಧ್ವನಿಯಲ್ಲಿ ಈ ವಾಕ್ಯವನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಹೇಳಿ."
    },
    {
        "filename": "synthetic_07_kn_male.mp3",
        "voice": "kn-IN-GaganNeural",
        "text": "ನಿಮ್ಮ ಧ್ವನಿ ಪರಿಶೀಲನೆ ಪ್ರಕ್ರಿಯೆ ಈಗ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ."
    },
    {
        "filename": "synthetic_08_en_female.mp3",
        "voice": "en-IN-NeerjaNeural",
        "text": "The bank has requested an additional security verification before access is granted."
    },
    {
        "filename": "synthetic_09_hi_female.mp3",
        "voice": "hi-IN-SwaraNeural",
        "text": "सुरक्षा के लिए कृपया दिए गए निर्देशों का पालन करें।"
    },
    {
        "filename": "synthetic_10_kn_female.mp3",
        "voice": "kn-IN-SapnaNeural",
        "text": "ಭದ್ರತೆಗಾಗಿ ದಯವಿಟ್ಟು ನೀಡಿರುವ ಸೂಚನೆಗಳನ್ನು ಅನುಸರಿಸಿ."
    }
]


# --------------------------------------------------
# GENERATE AUDIO
# --------------------------------------------------

async def generate_sample(sample):

    output_path = OUTPUT_DIR / sample["filename"]

    print(f"\nGenerating: {sample['filename']}")
    print(f"Voice: {sample['voice']}")

    try:
        communicate = edge_tts.Communicate(
            text=sample["text"],
            voice=sample["voice"],
            rate="-5%",
            volume="+0%"
        )

        await communicate.save(str(output_path))

        print("SUCCESS:", output_path.name)

    except Exception as error:
        print("FAILED:", sample["filename"])
        print("Reason:", error)


async def main():

    print("\n========== SYNTHETIC VOICE GENERATION ==========")

    for sample in samples:
        await generate_sample(sample)

    print("\n========== GENERATION SUMMARY ==========")

    generated_files = list(OUTPUT_DIR.glob("synthetic_*.mp3"))

    print("Generated recordings:", len(generated_files))
    print("Output folder:", OUTPUT_DIR)

    if len(generated_files) == len(samples):
        print("\nAll synthetic recordings generated successfully!")
    else:
        print("\nSome recordings are missing. Check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())
