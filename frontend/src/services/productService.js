import api from "./api";

/**
 * Busca produtos no banco de dados com filtros opcionais
 */
export async function getProducts(filters = {}) {
    const params = new URLSearchParams();

    if (filters.searchQuery) params.append("q", filters.searchQuery);
    if (filters.category && filters.category !== "Todos") params.append("category", filters.category);
    if (filters.bloco && filters.bloco !== "Todos") params.append("bloco", filters.bloco);
    if (filters.condition && filters.condition !== "Todos") params.append("condition", filters.condition);
    if (filters.sortBy) params.append("sortBy", filters.sortBy);
    if (filters.userId) params.append("user_id", filters.userId);
    if (filters.onlyFavorites) params.append("onlyFavorites", "true");

    const response = await api.get(`/products?${params.toString()}`);
    return response.data;
}

/**
 * Cadastra um novo produto no PostgreSQL
 */
export async function createProduct(produtoData) {
    const response = await api.post("/products", produtoData);
    return response.data;
}

/**
 * Incremento real de visualizações no banco
 */
export async function incrementProductView(productId) {
    try {
        const response = await api.post(`/products/${productId}/view`);
        return response.data;
    } catch (error) {
        console.warn("Não foi possível registrar visualização no backend:", error);
        return null;
    }
}

/**
 * Alterna favorito no banco para o usuário logado
 */
export async function toggleProductFavorite(productId, userId) {
    try {
        const response = await api.post(`/products/${productId}/favorite`, {
            usuario_id: userId
        });
        return response.data;
    } catch (error) {
        console.warn("Erro ao favoritar no backend:", error);
        return null;
    }
}

/**
 * Exclui um produto
 */
export async function deleteProduct(productId) {
    const response = await api.delete(`/products/${productId}`);
    return response.data;
}
