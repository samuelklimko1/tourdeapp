import { useState, useEffect } from "react";
import { getHealth, getTeam, getProducts, createProduct, updateProduct, deleteProduct } from "./api";
import ProductForm from "./ProductForm";
import ProductTable from "./ProductTable";
import StopsPage from "./StopsPage";

export default function App() {
  const isStopsPage = /^\/stops(?:\/|$)/.test(window.location.pathname);

  return (
    <>
      <header className="site-header">
        <div className="site-header-inner">
          <a className="brand-link" href="/" aria-label="Think different Academy home">
            <img src="/brand/logo-color.svg" alt="" width="289" height="90" />
          </a>
          <nav className="app-nav" aria-label="Main">
            <a href="/" aria-current={!isStopsPage ? "page" : undefined}>Home</a>
            <a href="/stops" aria-current={isStopsPage ? "page" : undefined}>Stops</a>
          </nav>
        </div>
      </header>
      {isStopsPage ? <StopsPage /> : <HomePage />}
    </>
  );
}

function HomePage() {
  const [products, setProducts] = useState([]);
  const [editingProduct, setEditingProduct] = useState(null);
  const [healthStatus, setHealthStatus] = useState(null);
  const [team, setTeam] = useState(null);

  async function loadProducts() {
    try {
      const data = await getProducts();
      setProducts(data);
    } catch (e) {
      console.error("Failed to load products:", e);
    }
  }

  useEffect(() => {
    loadProducts();
    getHealth()
      .then(({ status }) => setHealthStatus(status.toUpperCase()))
      .catch(() => setHealthStatus("Unavailable"));
    getTeam()
      .then(setTeam)
      .catch((error) => console.error("Failed to load team:", error));
  }, []);

  async function handleCreate(product) {
    await createProduct(product);
    loadProducts();
  }

  async function handleUpdate(id, product) {
    await updateProduct(id, product);
    setEditingProduct(null);
    loadProducts();
  }

  async function handleDelete(id) {
    await deleteProduct(id);
    loadProducts();
  }

  return (
    <>
      <main>
        <div className="page-banner">
          <div className="site-width">
            <h1>Think different Academy</h1>
            {healthStatus && <p role="status">Status: {healthStatus}</p>}
          </div>
        </div>
        <div className="site-width page-content">
          <ProductForm
            onSubmit={editingProduct ? (p) => handleUpdate(editingProduct.id, p) : handleCreate}
            initial={editingProduct}
            onCancel={editingProduct ? () => setEditingProduct(null) : null}
          />

          <ProductTable
            products={products}
            onEdit={setEditingProduct}
            onDelete={handleDelete}
          />
        </div>
      </main>

      {team && (
        <footer className="team-signature" aria-label="Project team">
          <div className="site-width">
            <strong>{team.name}</strong>
            <span>{team.members.join(", ")}</span>
          </div>
        </footer>
      )}
    </>
  );
}
