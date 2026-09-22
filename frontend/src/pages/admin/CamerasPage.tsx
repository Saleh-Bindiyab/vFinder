import React, { useEffect, useState } from "react";
import Badge from "../../components/ui/Badge";
import Spinner from "../../components/ui/Spinner";
import { deleteCamera, listCameras, updateCamera } from "../../services/api";
import type { Camera } from "../../types/api";

import CameraFeedPlayer from "../../components/camera/CameraFeedPlayer";
import VideoUploadModal from "../../components/camera/VideoUploadModal";

const CamerasPage: React.FC = () => {
  const [cameras, setCameras] = useState<Camera[]>([]);
  const [loading, setLoading] = useState(true);
  const [togglingId, setTogglingId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [activeStreamCam, setActiveStreamCam] = useState<Camera | null>(null);
  const [showUploadModal, setShowUploadModal] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try { setCameras(await listCameras()); }
    catch { /* offline */ }
    setLoading(false);
  };

  useEffect(() => { void fetchData(); }, []);

  const handleToggle = async (cam: Camera) => {
    setTogglingId(cam.id);
    try {
      const updated = await updateCamera(cam.id, { is_active: !cam.is_active });
      setCameras((prev) => prev.map((c) => (c.id === cam.id ? updated : c)));
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Update failed");
    }
    setTogglingId(null);
  };

  const handleDelete = async (id: string) => {
    if (!confirm(`Delete camera "${id}"? This will also cascade its zones and events.`)) return;
    setDeletingId(id);
    try {
      await deleteCamera(id);
      setCameras((prev) => prev.filter((c) => c.id !== id));
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Delete failed");
    }
    setDeletingId(null);
  };

  return (
    <div className="space-y-8">
      {/* Live Stream Modal */}
      {activeStreamCam && (
        <CameraFeedPlayer
          camera={activeStreamCam}
          onClose={() => setActiveStreamCam(null)}
        />
      )}

      {/* Video Upload Modal */}
      {showUploadModal && (
        <VideoUploadModal
          cameras={cameras}
          onClose={() => setShowUploadModal(false)}
          onSuccess={() => void fetchData()}
        />
      )}

      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Cameras</h1>
          <p className="text-slate-500 text-sm mt-0.5">Manage registered video feeds and upload footage</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowUploadModal(true)}
            className="px-4 py-2 rounded-xl text-sm font-semibold bg-brand-500 hover:bg-brand-600 text-white transition-all shadow-lg shadow-brand-500/20 flex items-center gap-2"
          >
            📤 Upload CCTV Video
          </button>
          <button
            id="refresh-cameras-btn"
            onClick={fetchData}
            className="px-4 py-2 rounded-xl text-sm font-medium bg-surface-700 border border-white/10 text-slate-300 hover:text-white transition-all"
          >
            ↻ Refresh
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex justify-center py-12"><Spinner size="lg" /></div>
      ) : cameras.length === 0 ? (
        <div className="text-center py-12 text-slate-500 text-sm">No cameras registered yet.</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {cameras.map((cam) => (
            <div
              key={cam.id}
              className={`bg-surface-800/60 border rounded-2xl p-5 space-y-4 transition-all ${cam.is_active ? "border-white/8" : "border-white/4 opacity-70"}`}
            >
              {/* Header */}
              <div className="flex items-start justify-between gap-3">
                <div className="w-10 h-10 rounded-xl bg-brand-500/15 border border-brand-500/20 flex items-center justify-center text-xl shrink-0">
                  📷
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-white truncate">{cam.name}</p>
                  <p className="text-xs text-slate-500 font-mono">{cam.id}</p>
                </div>
                <Badge variant={cam.is_active ? "active" : "completed"}>
                  {cam.is_active ? "Active" : "Inactive"}
                </Badge>
              </div>

              {/* Details */}
              <div className="space-y-1.5 text-sm">
                <div className="flex gap-2">
                  <span className="text-slate-500 w-20 shrink-0">Location</span>
                  <span className="text-slate-300 truncate">{cam.location}</span>
                </div>
                <div className="flex gap-2">
                  <span className="text-slate-500 w-20 shrink-0">Resolution</span>
                  <span className="text-slate-300">{cam.resolution ?? "—"}</span>
                </div>
                <div className="flex gap-2">
                  <span className="text-slate-500 w-20 shrink-0">FPS</span>
                  <span className="text-slate-300">{cam.fps}</span>
                </div>
                <div className="flex gap-2">
                  <span className="text-slate-500 w-20 shrink-0">Stream</span>
                  <span className="text-slate-400 text-xs truncate font-mono">{cam.stream_url}</span>
                </div>
              </div>

              {/* Actions */}
              <div className="space-y-2 pt-1">
                <button
                  onClick={() => setActiveStreamCam(cam)}
                  className="w-full py-2 rounded-xl text-xs font-semibold bg-brand-500/20 border border-brand-500/30 text-brand-300 hover:bg-brand-500/30 transition-all flex items-center justify-center gap-2"
                >
                  ▶ Watch Live CCTV Feed
                </button>
                <div className="flex gap-2">
                  <button
                    onClick={() => handleToggle(cam)}
                    disabled={togglingId === cam.id}
                    className={`flex-1 py-2 rounded-xl text-xs font-medium transition-all ${
                      cam.is_active
                        ? "bg-amber-500/10 border border-amber-500/20 text-amber-300 hover:bg-amber-500/20"
                        : "bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 hover:bg-emerald-500/20"
                    } disabled:opacity-40`}
                  >
                    {togglingId === cam.id ? <Spinner size="sm" className="mx-auto" /> : cam.is_active ? "Disable" : "Enable"}
                  </button>
                  <button
                    onClick={() => handleDelete(cam.id)}
                    disabled={deletingId === cam.id}
                    className="px-3 py-2 rounded-xl text-xs font-medium bg-red-500/10 border border-red-500/20 text-red-400 hover:bg-red-500/20 transition-all disabled:opacity-40"
                  >
                    {deletingId === cam.id ? <Spinner size="sm" /> : "Delete"}
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default CamerasPage;
