import { useEffect, useState } from "react";
import { Plus, Trash2, Edit, Armchair } from "lucide-react";
import api from "../api/axios";

const emptyForm = {
  event_code: "",
  name: "",
  venue: "",
  category: "concert",
  event_datetime: "",
  ticket_price: "",
  seats_available: "",
};

export default function AdminDashboard() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState("");

  const loadEvents = async () => {
    const { data } = await api.get("/api/events/search");
    setEvents(data);
  };

  useEffect(() => {
    loadEvents();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const payload = {
        ...form,
        event_datetime: new Date(form.event_datetime).toISOString(),
        ticket_price: Number(form.ticket_price),
        seats_available: Number(form.seats_available),
      };
      if (editingId) {
        await api.put(`/api/events/${editingId}`, payload);
      } else {
        await api.post("/api/events", payload);
      }
      setForm(emptyForm);
      setEditingId(null);
      loadEvents();
    } catch (err) {
      setError(err.response?.data?.detail || "Action failed");
    }
  };

  const handleEdit = (ev) => {
    setEditingId(ev.id);
    setForm({
      event_code: ev.event_code,
      name: ev.name,
      venue: ev.venue,
      category: ev.category,
      event_datetime: new Date(ev.event_datetime).toISOString().slice(0, 16),
      ticket_price: ev.ticket_price,
      seats_available: ev.seats_available,
    });
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this event?")) return;
    await api.delete(`/api/events/${id}`);
    loadEvents();
  };

  const handleAddSeats = async (id) => {
    const input = window.prompt("How many seats to add?");
    const seats = Number(input);
    if (!seats || seats < 1) return;
    try {
      await api.post(`/api/events/${id}/add-seats`, { seats });
      loadEvents();
    } catch (err) {
      alert(err.response?.data?.detail || "Could not add seats");
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-slate-900 mb-6">Admin Event Management</h1>
      {error && <div className="mb-4 p-3 bg-red-100 text-red-800 rounded-lg">{error}</div>}

      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl border shadow-sm mb-8 grid grid-cols-1 md:grid-cols-4 gap-4">
        <input required placeholder="Event Code (e.g. EVT-01)" value={form.event_code} onChange={(e) => setForm({ ...form, event_code: e.target.value })} className="border rounded-lg px-3 py-2 text-sm" />
        <input required placeholder="Event Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="border rounded-lg px-3 py-2 text-sm" />
        <input required placeholder="Venue" value={form.venue} onChange={(e) => setForm({ ...form, venue: e.target.value })} className="border rounded-lg px-3 py-2 text-sm" />
        <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="border rounded-lg px-3 py-2 text-sm">
          <option value="concert">Concert</option>
          <option value="conference">Conference</option>
          <option value="sports">Sports</option>
          <option value="theatre">Theatre</option>
        </select>
        <input required type="datetime-local" value={form.event_datetime} onChange={(e) => setForm({ ...form, event_datetime: e.target.value })} className="border rounded-lg px-3 py-2 text-sm" />
        <input required type="number" step="0.01" placeholder="Ticket Price" value={form.ticket_price} onChange={(e) => setForm({ ...form, ticket_price: e.target.value })} className="border rounded-lg px-3 py-2 text-sm" />
        <input required type="number" placeholder="Available Seats" value={form.seats_available} onChange={(e) => setForm({ ...form, seats_available: e.target.value })} className="border rounded-lg px-3 py-2 text-sm" />
        <div className="flex gap-2">
          <button type="submit" className="flex-1 bg-indigo-600 text-white rounded-lg px-4 py-2 text-sm font-medium flex items-center justify-center gap-1">
            <Plus className="w-4 h-4" /> {editingId ? "Update" : "Create"}
          </button>
          {editingId && (
            <button type="button" onClick={() => { setEditingId(null); setForm(emptyForm); }} className="border rounded-lg px-3 py-2 text-sm">
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="bg-white rounded-xl border overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th className="p-3">Code</th>
              <th className="p-3">Name</th>
              <th className="p-3">Date & Time</th>
              <th className="p-3">Price</th>
              <th className="p-3">Seats</th>
              <th className="p-3">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {events.map((ev) => (
              <tr key={ev.id}>
                <td className="p-3 font-mono">{ev.event_code}</td>
                <td className="p-3 font-medium">{ev.name}</td>
                <td className="p-3">{new Date(ev.event_datetime).toLocaleString()}</td>
                <td className="p-3">₹{ev.ticket_price}</td>
                <td className="p-3">{ev.seats_available}</td>
                <td className="p-3 flex gap-2">
                  <button onClick={() => handleAddSeats(ev.id)} title="Add Seats" className="p-1.5 bg-emerald-100 text-emerald-700 rounded"><Armchair className="w-4 h-4" /></button>
                  <button onClick={() => handleEdit(ev)} title="Edit" className="p-1.5 bg-amber-100 text-amber-700 rounded"><Edit className="w-4 h-4" /></button>
                  <button onClick={() => handleDelete(ev.id)} title="Delete" className="p-1.5 bg-red-100 text-red-700 rounded"><Trash2 className="w-4 h-4" /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}