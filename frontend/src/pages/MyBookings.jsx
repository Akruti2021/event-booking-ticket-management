import { useEffect, useState } from "react";
import api from "../api/axios";

export default function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState("");

  const fetchBookings = async () => {
    try {
      const { data } = await api.get("/api/bookings/me");
      setBookings(data);
    } catch {
      setError("Could not load bookings.");
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  const handleCancel = async (bookingId) => {
    if (!window.confirm("Are you sure you want to cancel this booking?")) return;
    try {
      await api.post(`/api/bookings/${bookingId}/cancel`);
      fetchBookings();
    } catch (err) {
      alert(err.response?.data?.detail || "Cancellation failed");
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-slate-900 mb-6">My Bookings</h1>
      {error && <p className="text-red-600 mb-4">{error}</p>}

      <div className="space-y-4">
        {bookings.map((b) => {
          const eventStarted = b.event && new Date(b.event.event_datetime) <= new Date();
          const canCancel = b.status === "confirmed" && !eventStarted;

          return (
            <div key={b.id} className="bg-white border rounded-xl p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-3 mb-1">
                  <h2 className="text-lg font-bold text-slate-900">{b.event?.name || `Event #${b.event_id}`}</h2>
                  <span
                    className={`text-xs font-semibold px-2.5 py-0.5 rounded-full uppercase ${
                      b.status === "confirmed" ? "bg-emerald-100 text-emerald-700" : "bg-slate-200 text-slate-600"
                    }`}
                  >
                    {b.status}
                  </span>
                </div>
                <p className="text-sm text-slate-600">
                  Venue: {b.event?.venue} • Event Date: {b.event ? new Date(b.event.event_datetime).toLocaleString() : "-"}
                </p>
                <p className="text-sm text-slate-700 mt-1">
                  Tickets: <strong>{b.tickets}</strong> • Total Paid: <strong>₹{b.total_price}</strong> • Booked on {new Date(b.booked_at).toLocaleDateString()}
                </p>
              </div>

              {canCancel && (
                <button
                  onClick={() => handleCancel(b.id)}
                  className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg text-sm font-medium self-start md:self-center"
                >
                  Cancel Booking
                </button>
              )}
            </div>
          );
        })}
        {bookings.length === 0 && <p className="text-slate-500">You have no bookings yet.</p>}
      </div>
    </div>
  );
}