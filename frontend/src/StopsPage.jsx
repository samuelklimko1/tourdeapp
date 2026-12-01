import { useEffect, useState } from "react";
import { getStops } from "./api";

const stopProperties = [
  ["wheelchair_accessible", "Wheelchair accessible"],
  ["has_shelter", "Shelter"],
  ["has_ticket_machine", "Ticket machine"],
];

export default function StopsPage() {
  const [stops, setStops] = useState(null);
  const [failed, setFailed] = useState(false);
  const [name, setName] = useState("");
  const [properties, setProperties] = useState({});

  useEffect(() => {
    const request = new AbortController();
    getStops(request.signal)
      .then(setStops)
      .catch(() => {
        if (!request.signal.aborted) setFailed(true);
      });

    return () => request.abort();
  }, []);

  const query = name.trim().toLowerCase();
  const activeProperties = Object.entries(properties).filter(([, value]) => value);
  const matchingStops = stops?.filter((stop) => (
    stop.name.toLowerCase().includes(query) &&
    activeProperties.every(([field, value]) => stop[field] === (value === "yes"))
  ));

  function clearSearch() {
    setName("");
    setProperties({});
  }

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
          <>
            <form className="stop-search" aria-label="Search stops" role="search" onSubmit={(event) => event.preventDefault()}>
              <label className="stop-search-name">
                Search by name
                <input type="search" name="name" value={name} onChange={(event) => setName(event.target.value)} />
              </label>
              {stopProperties.map(([field, label]) => (
                <label key={field}>
                  {label}
                  <select
                    name={field}
                    value={properties[field] ?? ""}
                    onChange={(event) => setProperties({ ...properties, [field]: event.target.value })}
                  >
                    <option value="">Any</option>
                    <option value="yes">Yes</option>
                    <option value="no">No</option>
                  </select>
                </label>
              ))}
              <button type="button" className="clear-search" onClick={clearSearch}>Clear filters</button>
            </form>
            <p className="stop-search-summary" role="status" aria-atomic="true">
              {matchingStops.length === 0
                ? "No stops match your search. Edit or clear the filters."
                : `${matchingStops.length} ${matchingStops.length === 1 ? "stop" : "stops"}`}
            </p>
            {matchingStops.length > 0 && (
              <ul className="stop-list" role="list">
                {matchingStops.map((stop) => (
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
          </>
        )}
      </div>
    </main>
  );
}
