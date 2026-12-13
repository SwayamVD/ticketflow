import Navbar from "./Navbar";

export default function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1 max-w-6xl mx-auto w-full px-5 py-8">
        {children}
      </main>
      <footer className="border-t border-border-subtle py-4 text-center text-xs text-text-faint">
        TicketFlow · FastAPI · scikit-learn · ChromaDB · Ollama
      </footer>
    </div>
  );
}
