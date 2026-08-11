const API_URL = "http://127.0.0.1:8000/api/v1";

// Função genérica para incluir o Token automaticamente nas requisições
async function request(endpoint, options = {}) {
  const token = localStorage.getItem("token");

  const headers = {
    "Content-Type": "application/json",
    ...(token && { Authorization: `Bearer ${token}` }),
    ...options.headers,
  };

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    // Se o token for inválido/expirado, desloga o usuário
    localStorage.removeItem("token");
    window.location.href = "/login";
    throw new Error("Sessão expirada. Faça login novamente.");
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Ocorreu um erro na requisição.");
  }

  // Respostas 204 (DELETE) não possuem corpo em JSON
  if (response.status === 204) return null;

  return response.json();
}

// Objeto com os métodos prontos para consumo nas telas
export const api = {
  // Autenticação
  login: (email, password) =>
    request("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  register: (email, password) =>
    request("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  // Produtos (CRUD)
  getProducts: () => request("/products"),

  createProduct: (productData) =>
    request("/products", {
      method: "POST",
      body: JSON.stringify(productData),
    }),

  updateProduct: (id, productData) =>
    request(`/products/${id}`, {
      method: "PUT",
      body: JSON.stringify(productData),
    }),

  deleteProduct: (id) =>
    request(`/products/${id}`, {
      method: "DELETE",
    }),

  generateCopy: (id) =>
    request(`/products/${id}/generate-copy`, {
      method: "POST",
    }),
};