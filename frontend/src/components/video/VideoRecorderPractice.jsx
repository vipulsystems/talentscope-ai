// frontend/src/components/VideoRecorderPractice.jsx
import { useState, useRef } from "react";
import axiosInstance from "../../api/axiosInstance";

export default function VideoRecorderPractice({ candidateId, onResult }) {
  const [recording, setRecording] = useState(false);
  const [videoURL, setVideoURL] = useState(null);
  const mediaRecorderRef = useRef(null);
  const recordedChunksRef = useRef([]);

  const startRecording = async () => {
    setRecording(true);
    const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
    mediaRecorderRef.current = new MediaRecorder(stream);
    mediaRecorderRef.current.ondataavailable = (e) => recordedChunksRef.current.push(e.data);
    mediaRecorderRef.current.start();
  };

  const stopRecording = () => {
    setRecording(false);
    mediaRecorderRef.current.stop();
    mediaRecorderRef.current.onstop = () => {
      const blob = new Blob(recordedChunksRef.current, { type: "video/webm" });
      const url = URL.createObjectURL(blob);
      setVideoURL(url);
      recordedChunksRef.current = [];
    };
  };

  const handleUploadPractice = async () => {
    if (!videoURL) return;
    const blob = await fetch(videoURL).then((r) => r.blob());
    const formData = new FormData();
    formData.append("video", blob, "practice.webm");
    formData.append("candidateId", candidateId);

    try {
      const res = await axiosInstance.post("/practice/analyze", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      onResult(res.data);
    } catch (err) {
      console.error(err);
      alert("Practice upload failed");
    }
  };

  return (
    <div>
      <video src={videoURL} controls width="320" />
      <div>
        {!recording ? (
          <button onClick={startRecording}>Start Recording</button>
        ) : (
          <button onClick={stopRecording}>Stop Recording</button>
        )}
        {videoURL && <button onClick={handleUploadPractice}>Upload Practice Video</button>}
      </div>
    </div>
  );
}
