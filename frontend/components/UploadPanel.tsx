"use client";
import { useState, useRef, useEffect } from "react";
import { Upload, FileText, CheckCircle, XCircle, Loader2 } from "lucide-react";
import { ingestPDF, fetchIngestions, IngestionLog } from "@/lib/api";

export default function UploadPanel() {
  const [logs, setLogs] = useState<IngestionLog[]>([]);
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchIngestions().then(setLogs).catch(console.error);
  }, []);

  const handleFile = async (file: File) => {
    if (!file.name.endsWith(".pdf")) {
      alert("Only PDF files are supported.");
      return;
    }
    setUploading(true);
    try {
      const log = await ingestPDF(file, "demo-user");
      setLogs((prev) => [log, ...prev]);
    } catch (e: any) {
      alert(e?.response?.data?.detail || "Ingestion failed.");
    } finally {
      setUploading(false);
    }
  };

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  return (
    <div className="flex flex-col gap-4 h-full">
      {/* Drop zone */}
      <div
        onDrop={onDrop}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onClick={() => inputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-8 flex flex-col items-center
          justify-center cursor-pointer transition-colors
          ${dragOver ? "border-blue-500 bg-blue-50" : "border-gray-300 hover:border-blue-400"}`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".pdf"
          className="hidden"
          onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
        />
        {uploading ? (
          <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
        ) : (
          <Upload className="w-8 h-8 text-gray-400" />
        )}
        <p className="mt-2 text-sm text-gray-500">
          {uploading ? "Processing PDF..." : "Drop PDF or click to upload"}
        </p>
      </div>

      {/* Ingestion log table */}
      <div className="flex-1 overflow-auto">
        <h2 className="text-sm font-semibold text-gray-600 mb-2">
          Ingestion History
        </h2>
        {logs.length === 0 ? (
          <p className="text-xs text-gray-400">No documents ingested yet.</p>
        ) : (
          <table className="w-full text-xs border-collapse">
            <thead>
              <tr className="bg-gray-100 text-gray-600">
                <th className="text-left p-2">File</th>
                <th className="text-left p-2">Pages</th>
                <th className="text-left p-2">Chunks</th>
                <th className="text-left p-2">By</th>
                <th className="text-left p-2">Status</th>
                <th className="text-left p-2">Time</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id} className="border-t border-gray-100">
                  <td className="p-2 flex items-center gap-1">
                    <FileText className="w-3 h-3 text-gray-400" />
                    <span className="truncate max-w-[120px]">{log.filename}</span>
                  </td>
                  <td className="p-2">{log.total_pages}</td>
                  <td className="p-2">{log.total_chunks}</td>
                  <td className="p-2">{log.ingested_by}</td>
                  <td className="p-2">
                    {log.status === "success" ? (
                      <CheckCircle className="w-4 h-4 text-green-500" />
                    ) : (
                      <XCircle className="w-4 h-4 text-red-500" />
                    )}
                  </td>
                  <td className="p-2 text-gray-400">
                    {new Date(log.ingested_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}