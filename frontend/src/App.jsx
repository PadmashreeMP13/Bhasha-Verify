
import { useEffect, useRef, useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

const languages = [
  { label: "English (India)", code: "en-IN" },
  { label: "Hindi", code: "hi-IN" },
  { label: "Kannada", code: "kn-IN" },
];

function App() {
  const [language, setLanguage] = useState("en-IN");
  const [userId, setUserId] = useState("TEST001");

  const [recording, setRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [audioUrl, setAudioUrl] = useState("");

  const [transcript, setTranscript] = useState("");
  const [enrollmentResult, setEnrollmentResult] = useState(null);
  const [verificationResult, setVerificationResult] = useState(null);
  const [spoofResult, setSpoofResult] = useState(null);

  const [loading, setLoading] = useState("");
  const [error, setError] = useState("");
  const [status, setStatus] = useState("Ready to record");

  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
      }

      if (audioUrl) {
        URL.revokeObjectURL(audioUrl);
      }
    };
  }, [audioUrl]);

  async function startRecording() {
    try {
      setError("");
      setTranscript("");
      setEnrollmentResult(null);
      setVerificationResult(null);
      setSpoofResult(null);

      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error(
          "Microphone access is unavailable. Use localhost or HTTPS."
        );
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });

      streamRef.current = stream;

      const mimeType = MediaRecorder.isTypeSupported(
        "audio/webm;codecs=opus"
      )
        ? "audio/webm;codecs=opus"
        : "audio/webm";

      const recorder = new MediaRecorder(stream, { mimeType });

      recorderRef.current = recorder;
      chunksRef.current = [];

      recorder.ondataavailable = event => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, {
          type: recorder.mimeType,
        });

        setAudioBlob(blob);
        setAudioUrl(URL.createObjectURL(blob));
        setStatus("Recording completed. Choose an operation.");

        stream.getTracks().forEach(track => track.stop());
        streamRef.current = null;
      };

      recorder.start();
      setRecording(true);
      setStatus("Recording your voice...");
    } catch (err) {
      setError(err.message || "Could not access your microphone.");
      setStatus("Recording unavailable");
    }
  }

  function stopRecording() {
    if (recorderRef.current?.state === "recording") {
      recorderRef.current.stop();
      setRecording(false);
    }
  }

  function validateInput() {
    if (!audioBlob) {
      setError("Please record your voice first.");
      return false;
    }

    if (!userId.trim()) {
      setError("Please enter a user ID.");
      return false;
    }

    return true;
  }

  async function sendAudio(endpoint, operation, extraFields = {}) {
    if (!validateInput()) return;

    setLoading(operation);
    setError("");

    try {
      const formData = new FormData();

      formData.append("file", audioBlob, "bhasha-recording.webm");

      Object.entries(extraFields).forEach(([key, value]) => {
        formData.append(key, value);
      });

      const response = await fetch(`${API_URL}${endpoint}`, {
        method: "POST",
        body: formData,
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || `${operation} failed.`);
      }

      return result;
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to the backend. Check whether FastAPI is running."
          : err.message
      );

      return null;
    } finally {
      setLoading("");
    }
  }

  async function enrollVoice() {
    const result = await sendAudio(
      "/api/voice/enroll",
      "enrollment",
      { user_id: userId.trim() }
    );

    if (result) {
      setEnrollmentResult(result);
      setStatus("Voice enrolled successfully!");
    }
  }

  async function verifyVoice() {
    const result = await sendAudio(
      "/api/voice/verify",
      "verification",
      { user_id: userId.trim() }
    );

    if (result) {
      setVerificationResult(result);
      setStatus("Voice comparison completed.");
    }
  }

  async function checkAntiSpoof() {
    const result = await sendAudio(
      "/api/voice/anti-spoof",
      "anti-spoofing"
    );

    if (result) {
      setSpoofResult(result);
      setStatus("Anti-spoofing analysis completed.");
    }
  }

  async function transcribeAudio() {
    const result = await sendAudio(
      "/api/speech/transcribe",
      "transcription",
      { language }
    );

    if (result) {
      setTranscript(result.transcript || "");
      setStatus("Speech recognized successfully!");
    }
  }

  function resetRecording() {
    if (recording) stopRecording();

    if (audioUrl) {
      URL.revokeObjectURL(audioUrl);
    }

    setAudioBlob(null);
    setAudioUrl("");
    setTranscript("");
    setEnrollmentResult(null);
    setVerificationResult(null);
    setSpoofResult(null);
    setError("");
    setStatus("Ready to record");
  }

  const isLoading = Boolean(loading);

  return (
    <div className="app">
      <nav className="navbar">
        <a className="brand" href="/">
          <span className="brand-icon">B</span>
          BHASHA<span>-VERIFY</span>
        </a>

        <div className="nav-right">
          <span className="security-dot"></span>
          Secure Voice Platform
        </div>
      </nav>

      <main className="main-container">
        <section className="hero">
          <div className="eyebrow">
            <span className="eyebrow-dot"></span>
            MULTILINGUAL VOICE AUTHENTICATION
          </div>

          <h1>
            Your voice.
            <br />
            <span>Your language. Your identity.</span>
          </h1>

          <p>
            Experience a simpler and more accessible way
            to verify your identity through voice.
          </p>
        </section>

        <section className="verification-card">
          <div className="card-header">
            <div>
              <div className="step-label">VOICE VERIFICATION PLATFORM</div>
              <h2>Let's get started</h2>
              <p>Enter your ID, choose a language and record your voice.</p>
            </div>

            <div className="shield-icon">✓</div>
          </div>

          <div className="form-section">
            <label htmlFor="userId">1. User ID</label>

            <input
              id="userId"
              type="text"
              value={userId}
              placeholder="Enter your user ID"
              disabled={recording || isLoading}
              onChange={e => setUserId(e.target.value)}
            />

            <p className="hint">
              Use the same ID during enrollment and verification.
            </p>
          </div>

          <div className="form-section language-section">
            <label htmlFor="language">2. Select your language</label>

            <select
              id="language"
              value={language}
              disabled={recording || isLoading}
              onChange={e => setLanguage(e.target.value)}
            >
              {languages.map(item => (
                <option key={item.code} value={item.code}>
                  {item.label}
                </option>
              ))}
            </select>

            <p className="hint">
              Language selection is used for speech transcription.
            </p>
          </div>

          <div className="record-section">
            <div className="step-label">3. VOICE RECORDING</div>

            <div className={`mic-circle ${recording ? "active" : ""}`}>
              <span className="mic-symbol">🎙</span>
            </div>

            <h3>
              {recording
                ? "Listening to your voice..."
                : audioBlob
                ? "Recording captured!"
                : "Ready to record?"}
            </h3>

            <p className="record-status">{status}</p>

            {!recording && !audioBlob && (
              <button
                className="primary-button"
                onClick={startRecording}
                disabled={isLoading}
              >
                ● Start Recording
              </button>
            )}

            {recording && (
              <button
                className="stop-button"
                onClick={stopRecording}
              >
                ■ Stop Recording
              </button>
            )}

            {audioBlob && !recording && (
              <div className="audio-controls">
                <audio controls src={audioUrl} />

                <button
                  className="secondary-button"
                  onClick={resetRecording}
                  disabled={isLoading}
                >
                  Record Again
                </button>
              </div>
            )}
          </div>

          {audioBlob && !recording && (
            <section className="operations-section">
              <div className="step-label">4. SELECT AN OPERATION</div>

              <div className="operation-grid">
                <button
                  className="operation-button"
                  onClick={enrollVoice}
                  disabled={isLoading}
                >
                  <span>01</span>
                  <strong>
                    {loading === "enrollment" ? "Enrolling..." : "Enroll Voice"}
                  </strong>
                  <small>Save your voice profile</small>
                </button>

                <button
                  className="operation-button"
                  onClick={verifyVoice}
                  disabled={isLoading}
                >
                  <span>02</span>
                  <strong>
                    {loading === "verification" ? "Verifying..." : "Verify Voice"}
                  </strong>
                  <small>Compare with enrolled voice</small>
                </button>

                <button
                  className="operation-button"
                  onClick={checkAntiSpoof}
                  disabled={isLoading}
                >
                  <span>03</span>
                  <strong>
                    {loading === "anti-spoofing" ? "Checking..." : "Anti-Spoofing"}
                  </strong>
                  <small>Analyze audio authenticity</small>
                </button>

                <button
                  className="operation-button"
                  onClick={transcribeAudio}
                  disabled={isLoading}
                >
                  <span>04</span>
                  <strong>
                    {loading === "transcription" ? "Transcribing..." : "Transcribe"}
                  </strong>
                  <small>Convert speech into text</small>
                </button>
              </div>
            </section>
          )}

          {error && (
            <div className="error-box" role="alert">
              {error}
            </div>
          )}

          {isLoading && (
            <div className="loading-box">
              <div className="spinner"></div>
              Processing your voice with {loading}...
            </div>
          )}

          {enrollmentResult && (
            <div className="result-box success-result">
              <div className="result-heading">✓ Voice Enrollment Successful</div>
              <p>User ID: <strong>{enrollmentResult.user_id}</strong></p>
              <p>
                Embedding dimension:{" "}
                <strong>{enrollmentResult.embedding_dimension}</strong>
              </p>
              <p>{enrollmentResult.message}</p>
            </div>
          )}

          {verificationResult && (
            <div className="result-box">
              <div className="result-heading">Voice Verification Result</div>
              <p>User ID: <strong>{verificationResult.user_id}</strong></p>
              <p>
                Similarity score:{" "}
                <strong>{verificationResult.similarity_score}</strong>
              </p>
              <p>{verificationResult.message}</p>
              <p className="result-disclaimer">
                Similarity score only. The acceptance threshold has not
                been calibrated.
              </p>
            </div>
          )}

          {spoofResult && (
            <div className="result-box">
              <div className="result-heading">Anti-Spoofing Analysis</div>
              <p>
                Predicted label:{" "}
                <strong>{spoofResult.predicted_label}</strong>
              </p>
              <p>
                Bona fide probability:{" "}
                <strong>
                  {(spoofResult.bonafide_probability * 100).toFixed(2)}%
                </strong>
              </p>
              <p>
                Spoof probability:{" "}
                <strong>
                  {(spoofResult.spoof_probability * 100).toFixed(2)}%
                </strong>
              </p>
              <p className="result-disclaimer">
                Experimental model output; not a guarantee of audio authenticity.
              </p>
            </div>
          )}

          {transcript && (
            <div className="transcript-box">
              <div className="transcript-heading">
                ✓ Recognized Speech
              </div>
              <p>{transcript}</p>
            </div>
          )}
        </section>

        <div className="bottom-note">
          🔒 Your voice is processed for this demonstration.
          Voice similarity and anti-spoofing results are experimental
          and are not bank-grade authentication decisions.
        </div>
      </main>

      <footer>
        © 2026 Bhasha-Verify · Multilingual Voice Verification
      </footer>
    </div>
  );
}

export default App;
