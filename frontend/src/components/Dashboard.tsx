import { useState, useEffect, type FormEvent } from 'react';
import { api } from '../services/api';

interface Product {
  id: number;
  title: string;
  description: string;
  price: number;
  sku: string;
  created_at: string;
}

interface DashboardProps {
  onLogout: () => void;
}

export function Dashboard({ onLogout }: DashboardProps) {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);

  // Form State
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('');
  const [sku, setSku] = useState('');

  // AI Modal State
  const [selectedCopy, setSelectedCopy] = useState<string | null>(null);
  const [loadingCopyId, setLoadingCopyId] = useState<number | null>(null);

  const fetchProducts = async () => {
    try {
      const response = await api.get('/products');
      setProducts(response.data);
    } catch (err) {
      console.error('Erro ao buscar produtos:', err);
    }
  };

  useEffect(() => {
    fetchProducts();
  }, []);

  const handleCreateProduct = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      await api.post('/products', {
        title,
        description,
        price: parseFloat(price),
        sku,
      });

      setTitle('');
      setDescription('');
      setPrice('');
      setSku('');
      setShowModal(false);
      fetchProducts();
    } catch (err) {
      alert('Erro ao cadastrar produto.');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateCopy = async (id: number) => {
    setLoadingCopyId(id);
    try {
      const response = await api.post(`/products/${id}/generate-copy`);
      setSelectedCopy(response.data.copy);
    } catch (err) {
      alert('Erro ao gerar copy.');
    } finally {
      setLoadingCopyId(null);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6">
      {/* Header */}
      <header className="max-w-6xl mx-auto flex justify-between items-center pb-6 border-b border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-blue-500">Seller Intelligence AI</h1>
          <p className="text-xs text-gray-400">Painel de Gestão de Anúncios</p>
        </div>
        <button
          onClick={onLogout}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-gray-300 text-sm font-medium rounded-lg border border-slate-700 transition-colors"
        >
          Sair
        </button>
      </header>

      {/* Main Content */}
      <main className="max-w-6xl mx-auto mt-8">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-xl font-semibold">Produtos Cadastrados ({products.length})</h2>
          <button
            onClick={() => setShowModal(true)}
            className="px-4 py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-medium rounded-lg shadow-lg transition-colors flex items-center gap-2 text-sm"
          >
            <span>+ Novo Produto</span>
          </button>
        </div>

        {/* Tabela de Produtos */}
        <div className="bg-slate-800 rounded-xl border border-slate-700 overflow-hidden shadow-xl">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-900/50 border-b border-slate-700 text-gray-400 text-xs uppercase tracking-wider">
                <th className="p-4">ID</th>
                <th className="p-4">Título</th>
                <th className="p-4">SKU</th>
                <th className="p-4">Preço</th>
                <th className="p-4 text-right">Ações de IA</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700/50 text-sm">
              {products.length === 0 ? (
                <tr>
                  <td colSpan={5} className="p-8 text-center text-gray-400">
                    Nenhum produto cadastrado até o momento.
                  </td>
                </tr>
              ) : (
                products.map((product) => (
                  <tr key={product.id} className="hover:bg-slate-700/30 transition-colors">
                    <td className="p-4 font-mono text-gray-400">#{product.id}</td>
                    <td className="p-4 font-medium text-white">{product.title}</td>
                    <td className="p-4 font-mono text-gray-300">{product.sku}</td>
                    <td className="p-4 font-semibold text-emerald-400">
                      R$ {product.price.toFixed(2)}
                    </td>
                    <td className="p-4 text-right">
                      <button
                        onClick={() => handleGenerateCopy(product.id)}
                        disabled={loadingCopyId === product.id}
                        className="px-3 py-1.5 bg-indigo-600/20 border border-indigo-500/40 text-indigo-300 hover:bg-indigo-600/40 text-xs font-semibold rounded-lg transition-colors inline-flex items-center gap-1"
                      >
                        {loadingCopyId === product.id ? 'Gerando...' : '✨ Gerar Copy IA'}
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </main>

      {/* Modal de Cadastro */}
      {showModal && (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center p-4 z-50">
          <div className="bg-slate-800 border border-slate-700 w-full max-w-lg p-6 rounded-2xl shadow-2xl">
            <h3 className="text-xl font-bold mb-4">Cadastrar Novo Produto</h3>
            <form onSubmit={handleCreateProduct} className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-gray-300 mb-1">Título do Produto</label>
                <input
                  type="text"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Ex: Teclado Mecânico RGB"
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-sm text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-gray-300 mb-1">Preço (R$)</label>
                  <input
                    type="number"
                    step="0.01"
                    required
                    value={price}
                    onChange={(e) => setPrice(e.target.value)}
                    placeholder="250.00"
                    className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-sm text-white focus:outline-none focus:border-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-300 mb-1">SKU</label>
                  <input
                    type="text"
                    required
                    value={sku}
                    onChange={(e) => setSku(e.target.value)}
                    placeholder="TEC-001"
                    className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-sm text-white focus:outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-300 mb-1">Descrição</label>
                <textarea
                  rows={3}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Detalhes e características do produto..."
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-sm text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div className="flex justify-end gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-sm font-medium rounded-lg"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-sm font-semibold rounded-lg"
                >
                  {loading ? 'Salvando...' : 'Salvar Produto'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal de Exibição da Copy da IA */}
      {selectedCopy && (
        <div className="fixed inset-0 bg-black/70 flex items-center justify-center p-4 z-50">
          <div className="bg-slate-800 border border-slate-700 w-full max-w-lg p-6 rounded-2xl shadow-2xl">
            <h3 className="text-xl font-bold mb-3 text-indigo-400">✨ Copy Gerada por IA</h3>
            <div className="p-4 bg-slate-900 rounded-xl border border-slate-700 text-sm text-gray-200 whitespace-pre-wrap font-mono">
              {selectedCopy}
            </div>
            <div className="flex justify-end gap-3 mt-4">
              <button
                onClick={() => navigator.clipboard.writeText(selectedCopy)}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-sm font-medium rounded-lg"
              >
                Copiar Texto
              </button>
              <button
                onClick={() => setSelectedCopy(null)}
                className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-sm font-medium rounded-lg"
              >
                Fechar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}