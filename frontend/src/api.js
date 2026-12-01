const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:3001/api";

export async function getHealth() {
  const res = await fetch(`${API_URL}/v1/health`);
  if (!res.ok) {
    throw new Error(`Health check failed (${res.status})`);
  }
  return res.json();
}

export async function getTeam() {
  const res = await fetch(`${API_URL}/v1/team`);
  if (!res.ok) {
    throw new Error(`Failed to load team (${res.status})`);
  }
  return res.json();
}

export async function getStops(signal) {
  const res = await fetch(`${API_URL}/v1/stops`, { signal });
  if (!res.ok) {
    throw new Error(`Failed to load stops (${res.status})`);
  }
  return res.json();
}

export async function getStop(id, signal) {
  const res = await fetch(`${API_URL}/v1/stops/${encodeURIComponent(id)}`, { signal });
  if (res.status === 404) return null;
  if (!res.ok) {
    throw new Error(`Failed to load stop (${res.status})`);
  }
  return res.json();
}

export async function getProducts() {
  const res = await fetch(`${API_URL}/product`);
  return res.json();
}

export async function createProduct(product) {
  const res = await fetch(`${API_URL}/product`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(product),
  });
  return res.json();
}

export async function updateProduct(id, product) {
  const res = await fetch(`${API_URL}/product/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(product),
  });
  if (res.status === 404) {
    const err = await res.json();
    throw new Error(err.message);
  }
  return res.json();
}

export async function deleteProduct(id) {
  const res = await fetch(`${API_URL}/product/${id}`, {
    method: "DELETE",
  });
  return res.json();
}
