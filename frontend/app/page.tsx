import UploadPanel from "@/components/UploadPanel";
import ChatPanel from "@/components/ChatPanel";

export default function Home() {
  return (
    <main className="flex h-screen bg-white">
      {/* Left — Upload + Ingestion History */}
      <aside className="w-[380px] border-r border-gray-200 p-4 flex flex-col">
        <h1 className="text-lg font-bold text-gray-800 mb-4">
          Healthcare AI Assistant
        </h1>
        <UploadPanel />
      </aside>

      {/* Right — Chat */}
      <section className="flex-1 flex flex-col">
        <div className="border-b px-6 py-3">
          <h2 className="text-sm font-semibold text-gray-600">Chat</h2>
        </div>
        <ChatPanel />
      </section>
    </main>
  );
}