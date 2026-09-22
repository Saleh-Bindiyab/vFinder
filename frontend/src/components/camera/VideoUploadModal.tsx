import React, { useRef, useState } from "react";
import Spinner from "../ui/Spinner";
import { uploadCctvVideo } from "../../services/api";
import type { Camera } from "../../types/api";

interface VideoUploadModalProps {
  cameras: Camera[];
  onClose: () => void;
  onSuccess: () => void;
}

const VideoUploadModal: React.FC<VideoUploadModalProps> = ({
  cameras,
  onClose,
  onSuccess,
}) => {
  const [file, setFile] = useState<File | null>(null);
  const [selectedCam, setSelectedCam] = useState<string>(cameras[0]?.id ?? "cam_01");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<{
    filename: string;
    frames_processed: number;
    total_detections: number;
    unique_plates_identified: string[];
    status: string;
  } | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setError(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setUploading(true);
    setError(null);
    setResult(null);

    try {
      const res = await uploadCctvVideo(file, selectedCam);
      setResult(res);
      onSuccess();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to upload and process video.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-md flex items-center justify-center p-4 animate-fade-in">
      <div className="bg-surface-900 border border-white/15 rounded-3xl max-w-lg w-full overflow-hidden shadow-2xl p-6 space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/10 pb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-brand-500/20 border border-brand-500/30 flex items-center justify-center text-xl">
              📹
            </div>
            <div>
              <h2 className="font-bold text-white text-lg">Upload CCTV Footage</h2>
              <p className="text-xs text-slate-400">Process pre-recorded video through vFinder AI pipeline</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-slate-400 hover:text-white"
          >
            ✕
          </button>
        </div>

        {/* Form */}
        {!result ? (
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Camera Selector */}
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">
                Assign to Camera
              </label>
              <select
                value={selectedCam}
                onChange={(e) => setSelectedCam(e.target.value)}
                className="w-full px-4 py-2.5 bg-surface-800 border border-white/10 rounded-xl text-white focus:outline-none focus:border-brand-500"
              >
                {cameras.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name} ({c.id})
                  </option>
                ))}
              </select>
            </div>

            {/* Dropzone */}
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-400 mb-2">
                Select Video File (.mp4, .avi, .mov, .mkv)
              </label>
              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className="border-2 border-dashed border-white/15 hover:border-brand-500/50 bg-surface-800/40 rounded-2xl p-6 text-center cursor-pointer transition-all hover:bg-surface-800/60"
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="video/mp4,video/avi,video/quicktime,video/x-matroska"
                  onChange={handleFileChange}
                  className="hidden"
                />
                <p className="text-3xl mb-2">📁</p>
                {file ? (
                  <p className="text-sm font-semibold text-brand-300 font-mono">{file.name} ({(file.size / (1024 * 1024)).toFixed(2)} MB)</p>
                ) : (
                  <>
                    <p className="text-sm font-medium text-slate-300">Drag & Drop CCTV video file here</p>
                    <p className="text-xs text-slate-500 mt-1">or click to browse local files</p>
                  </>
                )}
              </div>
            </div>

            {error && (
              <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-3 text-center text-xs text-red-300">
                {error}
              </div>
            )}

            {/* Submit Button */}
            <div className="flex gap-3 pt-2">
              <button
                type="button"
                onClick={onClose}
                disabled={uploading}
                className="flex-1 py-2.5 rounded-xl text-sm font-medium bg-surface-800 hover:bg-surface-700 text-slate-300"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={!file || uploading}
                className="flex-1 py-2.5 rounded-xl text-sm font-semibold bg-brand-500 hover:bg-brand-600 text-white disabled:opacity-40 transition-all flex items-center justify-center gap-2"
              >
                {uploading ? (
                  <>
                    <Spinner size="sm" /> Processing Vision Pipeline...
                  </>
                ) : (
                  "Process Video"
                )}
              </button>
            </div>
          </form>
        ) : (
          /* Processing Results Card */
          <div className="space-y-4 animate-slide-up">
            <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-2xl p-4 text-center space-y-2">
              <p className="text-3xl">✅</p>
              <p className="font-bold text-white text-base">Video Processing Complete!</p>
              <p className="text-xs text-slate-400 font-mono">{result.filename}</p>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs bg-surface-800/60 rounded-xl p-4 border border-white/8">
              <div>
                <p className="text-slate-500 uppercase font-semibold">Frames Analyzed</p>
                <p className="text-lg font-bold text-white">{result.frames_processed}</p>
              </div>
              <div>
                <p className="text-slate-500 uppercase font-semibold">Total Detections</p>
                <p className="text-lg font-bold text-white">{result.total_detections}</p>
              </div>
              <div className="col-span-2 border-t border-white/5 pt-2 mt-1">
                <p className="text-slate-500 uppercase font-semibold mb-1">Plates Identified</p>
                <div className="flex flex-wrap gap-1.5">
                  {result.unique_plates_identified.length > 0 ? (
                    result.unique_plates_identified.map((plate) => (
                      <span key={plate} className="px-2 py-0.5 rounded bg-surface-900 border border-white/10 font-mono text-xs text-brand-300">
                        {plate}
                      </span>
                    ))
                  ) : (
                    <span className="text-slate-500">None</span>
                  )}
                </div>
              </div>
            </div>

            <button
              onClick={onClose}
              className="w-full py-2.5 rounded-xl text-sm font-semibold bg-brand-500 hover:bg-brand-600 text-white transition-all"
            >
              Done
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default VideoUploadModal;
