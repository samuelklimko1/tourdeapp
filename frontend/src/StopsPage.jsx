import { useEffect, useState } from "react";
import { getStops } from "./api";

export default function StopsPage() {
  const [stops, setStops] = useState(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const request = new AbortController();
    getStops(request.signal)
      .then(setStops)
      .catch(() => {
        if (!request.signal.aborted) setFailed(true);
      });

    return () => request.abort();
  }, []);

  return (
    <main className="stops-page">
      <div className="page-banner">
        <div className="site-width">
          <h1>Stops</h1>
        </div>
      </div>
      <div className="site-width page-content">
        {failed && <p role="alert">Could not load the stops. Try refreshing the page.</p>}
        {!failed && stops === null && <p role="status">Loading stops…</p>}
        {stops?.length === 0 && <p role="status">No stops found.</p>}
        {stops?.length > 0 && (
          <ul className="stop-list" role="list">
            {stops.map((stop) => (
              <li key={stop.id}>
                <a className="stop-link" href={`/stops/${stop.id}`}>
                  {stop.image_url && (
                    <img src={stop.image_url} alt="" width="640" height="360" loading="lazy" />
                  )}
                  <span>{stop.name}</span>
                </a>
              </li>
            ))}
          </ul>
        )}
      </div>
    </main>
  );
}
