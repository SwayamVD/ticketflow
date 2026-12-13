import { Routes, Route } from "react-router-dom";
import Layout from "./components/layout/Layout";
import Submit from "./pages/Submit";
import Dashboard from "./pages/Dashboard";
import TicketDetail from "./pages/TicketDetail";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Submit />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/tickets/:ticketId" element={<TicketDetail />} />
      </Routes>
    </Layout>
  );
}
