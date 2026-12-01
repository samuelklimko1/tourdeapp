import { useEffect, useState } from "react";
import { getStop } from "./api";

const amenities = [
  ["wheelchair_accessible", "Wheelchair accessible"],
  ["has_shelter", "Shelter"],
  ["has_ticket_machine", "Ticket machine"],
];

export default function StopDetailPage({ id }) {
  const [detail, setDetail] = useState({ status: "loading" });

  useEffect(() => {
    const request = new AbortController();
    getStop(id, request.signal)
      .then((stop) => setDetail({ status: stop ? "ready" : "missing", stop }))
      .catch(() => {
        if (!request.signal.aborted) setDetail({ status: "failed" });
      });

    return () => request.abort();
  }, [id]);

  const { status, stop } = detail;
  return (
    <main>
      <div className="page-banner">
        <div className="site-width">
          <a className="back-link" href="/stops">Back to stops</a>
          <h1>{stop?.name ?? (status === "missing" ? "Stop not found" : "Stop details")}</h1>
        </div>
      </div>
      <div className="site-width page-content">
        {status === "loading" && <p role="status">Loading stop…</p>}
        {status === "missing" && <p role="status">This stop does not exist.</p>}
        {status === "failed" && <p role="alert">Could not load the stop. Try refreshing the page.</p>}
        {status === "ready" && (
          <div className="stop-detail">
            {stop.image_url && (
              <img src={stop.image_url} alt={`Photo of ${stop.name}`} width="640" height="360" />
            )}
            <section>
              <h2>Accessibility and facilities</h2>
              <dl className="stop-amenities">
                {amenities.map(([field, label]) => (
                  <div key={field}>
                    <dt>{label}</dt>
                    <dd>{stop[field] ? "Yes" : "No"}</dd>
                  </div>
                ))}
              </dl>
            </section>
          </div>
        )}
      </div>
    </main>
  );
}
