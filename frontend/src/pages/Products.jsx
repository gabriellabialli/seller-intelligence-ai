import { useState, useEffect } from "react";
import { api } from "../services/api";

export function Products() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(false);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [price, setPrice] = useState("");
  const [sku, setSku] = useState("");

  const [generatedCopy, setGeneratedCopy] = useState(null);

  useEffect(() => {
    loadProducts();
  }, []);

  async function loadProducts() {
    try {
      setLoading(true);
      const data = await api.getProducts();
      setProducts(data);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateProduct(e) {
    e.preventDefault();
    try {
      await api.createProduct({
        title,
        description,
        price: parseFloat(price),
        sku,
      });

      setTitle("");
      setDescription("");
      setPrice("");
      setSku("");

      loadProducts();
    } catch (error) {
      alert(error.message);
    }
  }

  async function handleDelete(id) {
    if (!confirm("Deseja realmente excluir este produto?")) return;
    try {
      await api.deleteProduct(id);
      loadProducts();
    } catch (error) {
      alert(error.message);
    }
  }

  async function handleGenerateCopy(id) {
    try {
      const data = await api.generateCopy(id);
      setGeneratedCopy(data.copy);
    } catch (error) {
      alert(error.message);
    }
  }

  function handleLogout() {
    localStorage.removeItem("token");
    window.location.href = "/login";
  }

  return (
    <div style={{ maxWidth: "800px", margin: "40px auto", fontFamily: "sans-serif", padding: "0 20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
        <h2>Painel de Produtos</h2>
        <button 
          onClick={handleLogout}
          style={{ padding: "8px 16px", backgroundColor: "#6c757d", color: "#fff", border: "none", borderRadius: "4px", cursor: "pointer" }}
        >
          Sair / Logout
        </button>
      </div>

      <hr />

      <div style={{ background: "#f8f9fa", padding: "20px", borderRadius: "8px", margin: "20px 0" }}>
        <h3>Cadastrar Novo Produto</h3>
        <form onSubmit={handleCreateProduct} style={{ display: "grid", gap: "12px" }}>
          <div>
            <label style={{ display: "block", marginBottom: "4px" }}>Título do Produto:</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
              placeholder="Ex: Zeiss Lens Wipes"
              style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
            />
          </div>

          <div>
            <label style={{ display: "block", marginBottom: "4px" }}>Descrição:</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              required
              placeholder="Ex: Lenços umedecidos para limpeza de lentes"
              rows={3}
              style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
            />
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
            <div>
              <label style={{ display: "block", marginBottom: "4px" }}>Preço (R$):</label>
              <input
                type="number"
                step="0.01"
                value={price}
                onChange={(e) => setPrice(e.target.value)}
                required
                placeholder="75.50"
                style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
              />
            </div>
            <div>
              <label style={{ display: "block", marginBottom: "4px" }}>SKU:</label>
              <input
                type="text"
                value={sku}
                onChange={(e) => setSku(e.target.value)}
                required
                placeholder="ZEISS-120U"
                style={{ width: "100%", padding: "8px", boxSizing: "border-box" }}
              />
            </div>
          </div>

          <button
            type="submit"
            style={{ padding: "10px", backgroundColor: "#28a745", color: "#fff", border: "none", borderRadius: "4px", cursor: "pointer", fontWeight: "bold" }}
          >
            + Cadastrar Produto
          </button>
        </form>
      </div>

      {generatedCopy && (
        <div style={{ background: "#e9ecef", padding: "15px", borderRadius: "8px", borderLeft: "5px solid #075e54", marginBottom: "20px" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h4 style={{ margin: 0 }}>Copy de Vendas Gerada pela IA:</h4>
            <button onClick={() => setGeneratedCopy(null)} style={{ cursor: "pointer" }}>Fechar</button>
          </div>
          <pre style={{ whiteSpace: "pre-wrap", marginTop: "10px", fontFamily: "inherit" }}>{generatedCopy}</pre>
        </div>
      )}

      <h3>Seus Produtos</h3>

      {loading ? (
        <p>Carregando produtos...</p>
      ) : products.length === 0 ? (
        <p style={{ color: "#6c757d" }}>Nenhum produto cadastrado até o momento.</p>
      ) : (
        <div style={{ display: "grid", gap: "15px" }}>
          {products.map((prod) => (
            <div
              key={prod.id}
              style={{ border: "1px solid #dee2e6", padding: "15px", borderRadius: "6px", backgroundColor: "#fff" }}
            >
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <h4 style={{ margin: "0 0 8px 0" }}>{prod.title}</h4>
                <strong style={{ color: "#28a745" }}>R$ {Number(prod.price).toFixed(2)}</strong>
              </div>
              <p style={{ margin: "0 0 10px 0", color: "#495057" }}>{prod.description}</p>
              <small style={{ color: "#868e96", display: "block", marginBottom: "12px" }}>SKU: {prod.sku}</small>

              <div style={{ display: "flex", gap: "10px" }}>
                <button
                  onClick={() => handleGenerateCopy(prod.id)}
                  style={{ padding: "6px 12px", backgroundColor: "#17a2b8", color: "#fff", border: "none", borderRadius: "4px", cursor: "pointer" }}
                >
                  Gerar Copy IA
                </button>
                <button
                  onClick={() => handleDelete(prod.id)}
                  style={{ padding: "6px 12px", backgroundColor: "#dc3545", color: "#fff", border: "none", borderRadius: "4px", cursor: "pointer" }}
                >
                  Excluir
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}