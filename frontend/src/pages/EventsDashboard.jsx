import { useEffect, useState } from "react";
import { Search, MapPin, Calendar, Users, IndianRupee, RotateCcw } from "lucide-react";
import api from "../api/axios";

const initialFilters = {
  name: "",
  venue: "",
  category: "",
  start_date: "",
  end_date: "",
  min_price: "",
  max_price: "",
};

export default function EventsDashboard() {
  const [events, setEvents] = useState([]);
  const [filters, setFilters] = useState(initialFilters);
  const [activeBookingId, setActiveBookingId] = useState(null);
  const [ticketCount, setTicketCount] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const fetchEvents = async (customFilters = filters) => {
    try {
      const rawParams = { ...customFilters };

      // Convert YYYY-MM-DD inputs to full ISO datetime bounds for FastAPI
      if (rawParams.start_date) {
        rawParams.start_date = new Date(`${rawParams.start_date}T00:00:00`).toISOString();
      }
      if (rawParams.end_date) {
        rawParams.end_date = new Date(`${rawParams.end_date}T23:59:59`).toISOString();
      }

      const params = Object.fromEntries(Object.entries(rawParams).filter(([, v]) => v !== ""));
      const endpoint = Object.keys(params).length > 0 ? "/api/events/search" : "/api/events";
      const { data } = await api.get(endpoint, { params });
      setEvents(data);
    } catch {
      setError("Failed to load events.");
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    setError("");
    fetchEvents();
  };

  const handleReset = () => {
    setFilters(initialFilters);
    setError("");
    fetchEvents(initialFilters);
  };

  const handleBook = async (ev) => {
    setError("");
    setMessage("");
    setSubmitting(true);
    try {
      await api.post(`/api/events/${ev.id}/book`, { tickets: Number(ticketCount) });
      setMessage(`Booked ${ticketCount} ticket(s) for ${ev.name}!`);
      setActiveBookingId(null);
      setTicketCount(1);
      fetchEvents();
    } catch (err) {
      setError(err.response?.data?.detail || "Booking failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-6 py-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-slate-900">Upcoming Events</h1>
        <p className="text-sm text-slate-500 mt-1">Browse, filter, and reserve your seats instantly.</p>
      </div>

      {message && (
        <div className="mb-5 p-3.5 bg-emerald-50 border border-emerald-200 text-emerald-800 rounded-xl text-sm font-medium">
          {message}
        </div>
      )}
      {error && (
        <div className="mb-5 p-3.5 bg-red-50 border border-red-200 text-red-800 rounded-xl text-sm font-medium">
          {error}
        </div>
      )}

      {/* Search & Filter Bar (Name, Venue, Category, Date Range, Price Range) */}
      <form
        onSubmit={handleSearch}
        className="bg-white p-4 rounded-2xl shadow-sm border border-slate-200 mb-8 space-y-3"
      >
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <input
            type="text"
            placeholder="Event name..."
            value={filters.name}
            onChange={(e) => setFilters({ ...filters, name: e.target.value })}
            className="border border-slate-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <input
            type="text"
            placeholder="Venue..."
            value={filters.venue}
            onChange={(e) => setFilters({ ...filters, venue: e.target.value })}
            className="border border-slate-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <select
            value={filters.category}
            onChange={(e) => setFilters({ ...filters, category: e.target.value })}
            className="border border-slate-300 rounded-xl px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            <option value="">All Categories</option>
            <option value="concert">Concert</option>
            <option value="conference">Conference</option>
            <option value="sports">Sports</option>
            <option value="theatre">Theatre</option>
          </select>
          <div className="grid grid-cols-2 gap-2">
            <input
              type="number"
              placeholder="Min ₹"
              value={filters.min_price}
              onChange={(e) => setFilters({ ...filters, min_price: e.target.value })}
              className="border border-slate-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <input
              type="number"
              placeholder="Max ₹"
              value={filters.max_price}
              onChange={(e) => setFilters({ ...filters, max_price: e.target.value })}
              className="border border-slate-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 items-center">
          <div className="flex items-center gap-2">
            <label className="text-xs font-medium text-slate-500 whitespace-nowrap">From:</label>
            <input
              type="date"
              value={filters.start_date}
              onChange={(e) => setFilters({ ...filters, start_date: e.target.value })}
              className="w-full border border-slate-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div className="flex items-center gap-2">
            <label className="text-xs font-medium text-slate-500 whitespace-nowrap">To:</label>
            <input
              type="date"
              value={filters.end_date}
              onChange={(e) => setFilters({ ...filters, end_date: e.target.value })}
              className="w-full border border-slate-300 rounded-xl px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div className="md:col-span-2 flex gap-2 justify-end">
            <button
              type="button"
              onClick={handleReset}
              className="border border-slate-300 hover:bg-slate-100 text-slate-700 rounded-xl px-4 py-2 text-sm font-medium flex items-center gap-1.5 cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" /> Reset
            </button>
            <button
              type="submit"
              className="bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl px-6 py-2 text-sm font-medium flex items-center gap-1.5 cursor-pointer"
            >
              <Search className="w-4 h-4" /> Search Events
            </button>
          </div>
        </div>
      </form>

      {/* Event Cards Grid */}
      {events.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-2xl border border-slate-200 text-slate-500">
          No events match your current filters.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 items-start">
          {events.map((ev) => {
            const isPast = new Date(ev.event_datetime) <= new Date();
            const isSoldOut = ev.seats_available === 0;
            const disabled = isPast || isSoldOut;
            const isBookingThis = activeBookingId === ev.id;

            return (
              <div
                key={ev.id}
                className={`bg-white rounded-2xl shadow-sm border transition-all p-6 flex flex-col justify-between ${
                  isBookingThis ? "border-indigo-500 ring-2 ring-indigo-500/20" : "border-slate-200 hover:shadow-md"
                }`}
              >
                <div>
                  <div className="flex justify-between items-center mb-3">
                    <span className="text-xs font-semibold uppercase tracking-wide px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700">
                      {ev.category}
                    </span>
                    <span className="text-xs font-mono text-slate-400">{ev.event_code}</span>
                  </div>

                  <h2 className="text-lg font-bold text-slate-900 mb-4">{ev.name}</h2>

                  <div className="space-y-2 text-sm text-slate-600">
                    <p className="flex items-center gap-2">
                      <MapPin className="w-4 h-4 text-indigo-500 shrink-0" />
                      <span>{ev.venue}</span>
                    </p>
                    <p className="flex items-center gap-2">
                      <Calendar className="w-4 h-4 text-indigo-500 shrink-0" />
                      <span>{new Date(ev.event_datetime).toLocaleString()}</span>
                    </p>
                    <p className="flex items-center gap-2">
                      <Users className="w-4 h-4 text-indigo-500 shrink-0" />
                      <span className={isSoldOut ? "text-red-600 font-medium" : ""}>
                        {ev.seats_available} seats left
                      </span>
                    </p>
                    <p className="flex items-center gap-2 font-semibold text-slate-900 pt-1">
                      <IndianRupee className="w-4 h-4 text-emerald-600 shrink-0" />
                      <span>{ev.ticket_price} per ticket</span>
                    </p>
                  </div>
                </div>

                {/* Inline Booking Controls directly inside the same card */}
                {isBookingThis ? (
                  <div className="mt-5 pt-4 border-t border-slate-200 bg-slate-50 -mx-6 -mb-6 p-5 rounded-b-2xl">
                    <div className="flex items-center justify-between mb-3">
                      <label className="text-sm font-medium text-slate-700">Tickets:</label>
                      <input
                        type="number"
                        min="1"
                        max={ev.seats_available}
                        value={ticketCount}
                        onChange={(e) => setTicketCount(e.target.value)}
                        className="w-24 border border-slate-300 bg-white rounded-lg px-3 py-1.5 text-sm font-semibold text-right focus:outline-none focus:ring-2 focus:ring-indigo-500"
                      />
                    </div>

                    <div className="flex items-center justify-between text-sm mb-4">
                      <span className="text-slate-500">Total Amount:</span>
                      <span className="text-base font-bold text-slate-900">
                        ₹{(Number(ev.ticket_price) * Number(ticketCount || 0)).toFixed(2)}
                      </span>
                    </div>

                    <div className="flex gap-2">
                      <button
                        type="button"
                        disabled={submitting}
                        onClick={() => {
                          setActiveBookingId(null);
                          setTicketCount(1);
                          setError("");
                        }}
                        className="flex-1 py-2 px-3 rounded-xl border border-slate-300 bg-white hover:bg-slate-100 text-slate-700 text-sm font-medium cursor-pointer"
                      >
                        Cancel
                      </button>
                      <button
                        type="button"
                        disabled={submitting}
                        onClick={() => handleBook(ev)}
                        className="flex-1 py-2 px-3 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium cursor-pointer"
                      >
                        {submitting ? "Booking..." : "Confirm Booking"}
                      </button>
                    </div>
                  </div>
                ) : (
                  <button
                    disabled={disabled}
                    onClick={() => {
                      setActiveBookingId(ev.id);
                      setTicketCount(1);
                      setError("");
                      setMessage("");
                    }}
                    className={`mt-5 w-full py-2.5 rounded-xl font-medium text-sm transition ${
                      disabled
                        ? "bg-slate-100 text-slate-400 cursor-not-allowed"
                        : "bg-indigo-600 hover:bg-indigo-700 text-white cursor-pointer"
                    }`}
                  >
                    {isPast ? "Event Started" : isSoldOut ? "Sold Out" : "Book Tickets"}
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}