import React, { useEffect, useRef, useState } from "react";
import axiosInstance from "../../api/axiosInstance";
import "../../css/VideoRecorder.css";

export default function VideoRecorder({
  mode = "interview", // "interview" | "practice"
  interviewId,
  candidateId,
}) {
  const videoRef = useRef(null);
  const recorderRef = useRef(null);
  const chunksRef = useRef([]);

  const [stream, setStream] = useState(null);
  const [recording, setRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const timerRef = useRef(null);

  /* ================= CAMERA ================= */

  useEffect(() => {
    initCamera();
    return stopCamera;
  }, []);

  const initCamera = async () => {
    try {
      const s = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true,
      });
      setStream(s);
      videoRef.current.srcObject = s;
    } catch {
      alert("Camera & microphone permission required");
    }
  };

  const stopCamera = () => {
    stream?.getTracks().forEach((t) => t.stop());
  };

  /* ================= RECORD ================= */

  const startRecording = () => {
    chunksRef.current = [];
    const recorder = new MediaRecorder(stream, {
      mimeType: "video/webm",
    });

    recorder.ondataavailable = (e) =>
      e.data.size && chunksRef.current.push(e.data);

    recorder.onstop = uploadVideo;

    recorder.start();
    recorderRef.current = recorder;
    setRecording(true);

    timerRef.current = setInterval(() => {
      setSeconds((s) => s + 1);
    }, 1000);
  };

  const stopRecording = () => {
    recorderRef.current?.stop();
    clearInterval(timerRef.current);
    setRecording(false);
  };

  /* ================= UPLOAD ================= */

  const uploadVideo = async () => {
    const blob = new Blob(chunksRef.current, { type: "video/webm" });
    const formData = new FormData();
    formData.append("video", blob);

    try {
      if (mode === "practice") {
        // 🔑 PRACTICE ROUTE
        await axiosInstance.post("/practice/analyze", formData);
        alert("Practice analysis completed");
      } else {
        // 🔑 REAL INTERVIEW ROUTE
        formData.append("interviewId", interviewId);
        formData.append("candidateId", candidateId);

        await axiosInstance.post("/analysis/perform", formData);
        alert("Interview submitted successfully");
      }
    } catch (err) {
      console.error(err);
      alert("Video upload failed");
    }

    setSeconds(0);
  };

  /* ================= UI ================= */

  return (
    <div className="video-recorder">
      <video
        ref={videoRef}
        autoPlay
        muted
        playsInline
        className="video-preview"
      />

      <div className="controls">
        <span className="timer">
          ⏱ {String(Math.floor(seconds / 60)).padStart(2, "0")}:
          {String(seconds % 60).padStart(2, "0")}
        </span>

        {!recording ? (
          <button className="btn start" onClick={startRecording}>
            Start
          </button>
        ) : (
          <button className="btn stop" onClick={stopRecording}>
            Stop & Submit
          </button>
        )}
      </div>

      {mode === "practice" && (
        <p className="practice-note">
          Practice mode — visible only to you
        </p>
      )}
    </div>
  );
}
