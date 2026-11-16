import { useState, useEffect, useMemo, useCallback } from 'react';
import { Header } from './components/Header';
import { CategoryBar } from './components/CategoryBar';
import { FilterBar } from './components/FilterBar';
import { ItemCard } from './components/ItemCard';
import { ItemListItem } from './components/ItemListItem';
import { ItemDetailModal } from './components/ItemDetailModal';
import { NewItemModal } from './components/NewItemModal';
import { PaletteShowcaseModal } from './components/PaletteShowcaseModal';
import { MobileBottomNav } from './components/MobileBottomNav';
import { AuthModal } from './components/AuthModal';
import { getProducts, createProduct, deleteProduct, incrementProductView, toggleProductFavorite } from './services/productService';
import { getStoredUser, setStoredUser, clearStoredUser } from './services/authService';
import { useLanguage } from './i18n/LanguageContext';
import { Sparkles } from 'lucide-react';
import './index.css';
import './App.css';

export default function App() {
  const { lang, t } = useLanguage();

  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState(() => getStoredUser());

  useEffect(() => {
    setStoredUser(currentUser);
  }, [currentUser]);

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  
  const [favoriteIds, setFavoriteIds] = useState(() => {
    const saved = localStorage.getItem('unifor_marketplace_favs');
    if (saved) {
      try { return JSON.parse(saved); } catch (e) { console.error(e); }
    }
    return [];
  });

  useEffect(() => {
    localStorage.setItem('unifor_marketplace_favs', JSON.stringify(favoriteIds));
  }, [favoriteIds]);

  // Carrega produtos da API (com suporte a fallback caso o backend esteja iniciando)
  const fetchProductsFromApi = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getProducts();
      if (Array.isArray(data) && data.length > 0) {
        setItems(data);
      } else {
        // Se a API retornou vazia ou banco zerado, mantém fallback
        setItems(prev => prev.length > 0 ? prev : []);
      }
    } catch (error) {
      console.warn("Backend indisponível no momento, carregando itens padrão de demonstração...", error);
      setItems([
        {
          id: '1',
          title: 'Kit Arduino Uno R3 + Sensores',
          description: 'Usado por 1 semestre na disciplina de Hardware. Funciona perfeitamente.',
          price: 120,
          isDonation: false,
          category: 'Eletrônicos & Hardware',
          condition: 'Usado - Bom Estado',
          location: 'Bloco N (CCT)',
          images: ['https://images.unsplash.com/photo-1553406830-ef2513450d76?auto=format&fit=crop&w=800&q=80'],
          seller: { name: 'Lucas Ferreira', course: 'Ciência da Computação', semester: '6º Semestre', whatsapp: '5585988776655', verifiedStudent: true },
          createdAt: 'Hoje', views: 84, favoritesCount: 2, tags: ['arduino', 'cct']
        },
        {
          id: '2',
          title: 'Cálculo I - Stewart (Volume 1)',
          description: 'Livro do Stewart, algumas marcações a lápis mas super conservado.',
          price: 0,
          isDonation: true,
          category: 'Livros & Apostilas',
          condition: 'Seminovo',
          location: 'Biblioteca Central',
          images: ['https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=800&q=80'],
          seller: { name: 'Mariana Duarte', course: 'Engenharia Civil', semester: '8º Semestre', whatsapp: '5585999887766', verifiedStudent: true },
          createdAt: 'Ontem', views: 142, favoritesCount: 5, tags: ['calculo', 'livro']
        }
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchProductsFromApi();
  }, [fetchProductsFromApi]);

  // Filter states
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('Todos');
  const [onlyDonations, setOnlyDonations] = useState(false);
  const [onlyFavorites, setOnlyFavorites] = useState(false);
  const [selectedBloco, setSelectedBloco] = useState('Todos');
  const [selectedCondition, setSelectedCondition] = useState('Todos');
  const [sortBy, setSortBy] = useState('recent');
  const [viewMode, setViewMode] = useState('grid');

  // State of modais
  const [quickViewItem, setQuickViewItem] = useState(null);
  const [isNewItemModalOpen, setIsNewItemModalOpen] = useState(false);
  const [isPaletteModalOpen, setIsPaletteModalOpen] = useState(false);

  // Notification (Toast)
  const [toastMessage, setToastMessage] = useState(null);
  const showToast = (msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3000);
  };

  // Ações de Favorito com sincronização no backend
  const handleToggleFavorite = async (id) => {
    setFavoriteIds(prev => {
      const exists = prev.includes(id);
      const updated = exists ? prev.filter(f => f !== id) : [...prev, id];
      showToast(exists ? 'Item removido dos salvos' : 'Item salvo com sucesso! ❤️');
      return updated;
    });

    if (currentUser?.id) {
      await toggleProductFavorite(id, currentUser.id);
    }
  };

  // Abrir detalhes com contador real de visualizações
  const handleOpenQuickView = (item) => {
    setQuickViewItem(item);
    
    // Incremento real no PostgreSQL
    incrementProductView(item.id).then(res => {
      if (res && res.views) {
        setItems(prev => prev.map(p => p.id === item.id ? { ...p, views: res.views } : p));
        setQuickViewItem(current => current && current.id === item.id ? { ...current, views: res.views } : current);
      }
    });
  };

  const handleAddItem = async (newItem) => {
    try {
      if (!currentUser) {
        showToast("Erro: Você precisa fazer login para anunciar!");
        setIsAuthModalOpen(true);
        return;
      }

      const produtoParaBackend = {
        title: newItem.title,
        description: newItem.description,
        price: Number(newItem.price) || 0,
        category: newItem.category,
        condition: newItem.condition,
        location: newItem.location,
        images: newItem.images || [],
        isDonation: newItem.isDonation,
        usuario_id: currentUser.id
      };

      const res = await createProduct(produtoParaBackend);

      const itemSalvo = {
        ...newItem,
        id: res.id || String(Date.now()), 
        seller: {
          name: currentUser.name,
          whatsapp: currentUser.whatsapp || "Não informado",
          verifiedStudent: currentUser.verifiedStudent ?? true
        },
        favoritesCount: 0,
        views: 1,
        createdAt: "Agora"
      };

      setItems(prev => [itemSalvo, ...prev]);
      setIsNewItemModalOpen(false);
      showToast(t('toast.itemCreated'));

    } catch (error) {
      console.error("Erro ao salvar produto:", error);
      showToast(lang === 'en' ? 'Error publishing listing. Check if backend is running.' : 'Erro ao publicar o anúncio. Verifique se o backend está rodando!');
    }
  };

  // Excluir anúncio
  const handleDeleteItem = async (itemId) => {
    try {
      await deleteProduct(itemId);
      setItems(prev => prev.filter(item => String(item.id) !== String(itemId)));
      showToast(t('toast.itemDeleted'));
      setQuickViewItem(null); 
    } catch (error) {
      console.error("Erro ao excluir item:", error);
      showToast(lang === 'en' ? 'Error deleting listing.' : 'Erro ao excluir o anúncio.');
    }
  };

  const handleContactWhatsApp = (item) => {
    const cleanNum = item.seller.whatsapp.replace(/\D/g, '');
    const priceText = item.isDonation 
      ? (lang === 'en' ? 'Free Donation 🎁' : 'Doação Grátis 🎁') 
      : (lang === 'en' ? `BRL ${item.price}` : `R$ ${item.price}`);
    const text = lang === 'en'
      ? `Hello ${item.seller.name}! I saw your listing on UniDesapego UNIFOR: *${item.title}* (${priceText}). Is it still available? I would like to arrange handover at ${item.location}!`
      : `Olá ${item.seller.name}! Vi seu anúncio no UniDesapego UNIFOR: *${item.title}* (${priceText}). Ainda está disponível? Gostaria de combinar no ${item.location}!`;
    const url = `https://wa.me/${cleanNum}?text=${encodeURIComponent(text)}`;
    window.open(url, '_blank');
  };

  const handleResetFilters = () => {
    setSearchQuery('');
    setSelectedCategory('Todos');
    setOnlyDonations(false);
    setOnlyFavorites(false);
    setSelectedBloco('Todos');
    setSelectedCondition('Todos');
    setSortBy('recent');
  };

  // Login/logout logic
  const handleLogin = (user) => {
    setCurrentUser(user);
    showToast(`${t('toast.welcome')}, ${user.name}! 🎓`);
  };

  const handleLogout = () => {
    clearStoredUser();
    setCurrentUser(null);
    showToast(t('toast.loggedOut'));
    setIsAuthModalOpen(false);
  };

  const categoryCounts = useMemo(() => {
    const counts = { 'Todos': items.length, 'Doação': 0 };
    items.forEach(i => {
      if (i.isDonation) counts['Doação'] = (counts['Doação'] || 0) + 1;
      counts[i.category] = (counts[i.category] || 0) + 1;
    });
    return counts;
  }, [items]);


  const filteredItems = useMemo(() => {
    return items.filter(item => {
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchesTitle = item.title.toLowerCase().includes(q);
        const matchesDesc = item.description.toLowerCase().includes(q);
        const matchesCat = item.category.toLowerCase().includes(q);
        if (!matchesTitle && !matchesDesc && !matchesCat) return false;
      }
      if (selectedCategory !== 'Todos') {
        if (selectedCategory === 'Doação' && !item.isDonation) return false;
        if (selectedCategory !== 'Doação' && item.category !== selectedCategory) return false;
      }
      if (onlyDonations && !item.isDonation) return false;
      if (onlyFavorites && !favoriteIds.includes(item.id)) return false;
      if (selectedBloco !== 'Todos' && item.location !== selectedBloco) return false;
      if (selectedCondition !== 'Todos' && item.condition !== selectedCondition) return false;
      return true;
    }).sort((a, b) => {
      if (sortBy === 'price-asc') return a.price - b.price;
      if (sortBy === 'price-desc') return b.price - a.price;
      if (sortBy === 'popular') return b.favoritesCount - a.favoritesCount;
      return b.id.localeCompare(a.id);
    });
  }, [items, searchQuery, selectedCategory, onlyDonations, onlyFavorites, favoriteIds, selectedBloco, selectedCondition, sortBy]);

  const donationCount = useMemo(() => items.filter(i => i.isDonation).length, [items]);

  return (
    <div className="min-h-screen bg-[#F8F7FA] text-[#2D233F] pb-24 md:pb-12 font-sans selection:bg-[#F79EB1] selection:text-[#473469]">
      
      {toastMessage && (
        <div className="fixed top-20 right-4 z-50 bg-[#473469] text-[#F2E7D2] text-xs font-bold px-4 py-3 rounded-2xl shadow-xl border border-[#F79EB1] animate-bounce flex items-center space-x-2">
          <Sparkles className="w-4 h-4 text-[#F79EB1]" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Function it pass for the header open the model*/}
      <Header
        searchQuery={searchQuery} setSearchQuery={setSearchQuery}
        onlyDonations={onlyDonations} setOnlyDonations={setOnlyDonations}
        onlyFavorites={onlyFavorites} setOnlyFavorites={setOnlyFavorites}
        favoritesCount={favoriteIds.length} totalItemsCount={items.length}
        donationCount={donationCount}
        onOpenNewItemModal={() => {
          // If you're not logged in, prompt login
          if (!currentUser) {
            setIsAuthModalOpen(true);
            showToast(t('toast.loginRequired'));
          } else {
            setIsNewItemModalOpen(true);
          }
        }}
        onOpenPaletteModal={() => setIsPaletteModalOpen(true)}
        selectedCategory={selectedCategory} setSelectedCategory={setSelectedCategory}
        currentUser={currentUser}
        onOpenAuthModal={() => setIsAuthModalOpen(true)}
      />

      <CategoryBar
        selectedCategory={selectedCategory}
        onSelectCategory={(cat) => {
          setSelectedCategory(cat);
          setOnlyDonations(cat === 'Doação');
        }}
        categoryCounts={categoryCounts}
      />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-5">
        <div className="bg-gradient-to-r from-[#473469] via-[#3E2D5E] to-[#4C5E91] text-white p-5 sm:p-7 rounded-3xl shadow-xl border border-[#AE8FBA]/30 relative overflow-hidden">
          <div className="relative z-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div>
              <h2 className="text-xl sm:text-2xl lg:text-3xl font-extrabold text-[#F2E7D2] tracking-tight">
                {t('hero.title')}
              </h2>
              <p className="text-xs sm:text-sm text-[#AE8FBA] mt-1.5 max-w-2xl leading-relaxed">
                {t('hero.subtitle')}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-5">
        <FilterBar
          sortBy={sortBy} setSortBy={setSortBy}
          selectedBloco={selectedBloco} setSelectedBloco={setSelectedBloco}
          selectedCondition={selectedCondition} setSelectedCondition={setSelectedCondition}
          viewMode={viewMode} setViewMode={setViewMode}
          totalFilteredCount={filteredItems.length}
          onResetFilters={handleResetFilters}
        />
      </div>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-6">
        {filteredItems.length === 0 ? (
          <div className="bg-white rounded-3xl p-10 text-center border border-[#AE8FBA]/20 shadow-xs max-w-lg mx-auto my-12">
            <h3 className="text-lg font-bold text-[#473469] mb-1">{t('empty.title')}</h3>
            <p className="text-xs text-gray-500 mb-6">{t('empty.subtitle')}</p>
            <button onClick={handleResetFilters} className="px-4 py-2.5 bg-[#473469] text-white text-xs font-bold rounded-xl shadow-xs transition hover:bg-[#352552]">
              {t('empty.clearButton')}
            </button>
          </div>
        ) : viewMode === 'grid' ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
            {filteredItems.map(item => (
              <ItemCard
                key={item.id} item={item}
                isFavorite={favoriteIds.includes(item.id)}
                onToggleFavorite={handleToggleFavorite}
                onQuickView={handleOpenQuickView}
                onContactWhatsApp={handleContactWhatsApp}
              />
            ))}
          </div>
        ) : (
          <div className="space-y-3">
            {filteredItems.map(item => (
              <ItemListItem
                key={item.id} item={item}
                isFavorite={favoriteIds.includes(item.id)}
                onToggleFavorite={handleToggleFavorite}
                onQuickView={handleOpenQuickView}
                onContactWhatsApp={handleContactWhatsApp}
              />
            ))}
          </div>
        )}
      </main>

      <ItemDetailModal
        item={quickViewItem} onClose={() => setQuickViewItem(null)}
        currentUser={currentUser}
        isFavorite={quickViewItem ? favoriteIds.includes(quickViewItem.id) : false}
        onToggleFavorite={handleToggleFavorite}
        onContactWhatsApp={handleContactWhatsApp}
        onDeleteItem={handleDeleteItem}
      />

      <NewItemModal
        isOpen={isNewItemModalOpen} onClose={() => setIsNewItemModalOpen(false)}
        onAddItem={handleAddItem}
        currentUser={currentUser}
      />

      <PaletteShowcaseModal
        isOpen={isPaletteModalOpen} onClose={() => setIsPaletteModalOpen(false)}
      />

    
      {/* Here is the connected authentication modal */}
  
      <AuthModal 
        isOpen={isAuthModalOpen}
        onClose={() => setIsAuthModalOpen(false)}
        currentUser={currentUser}
        onLogin={handleLogin}
        onLogout={handleLogout}
      />

      <MobileBottomNav
        activeTab={onlyDonations ? 'donations' : onlyFavorites ? 'favorites' : 'all'}
        setActiveTab={(tab) => {
          setOnlyDonations(tab === 'donations');
          setOnlyFavorites(tab === 'favorites');
          if (tab === 'donations') setSelectedCategory('Doação');
          else setSelectedCategory('Todos');
        }}
        favoritesCount={favoriteIds.length} donationCount={donationCount}
        onOpenNewItemModal={() => {
          if (!currentUser) {
            setIsAuthModalOpen(true);
            showToast("Faça login para desapegar de um item!");
          } else {
            setIsNewItemModalOpen(true);
          }
        }}
        onOpenPaletteModal={() => setIsPaletteModalOpen(true)}
      />

      <footer className="mt-16 border-t border-[#AE8FBA]/20 py-8 bg-white text-center text-xs text-[#AE8FBA]">
        <div className="max-w-7xl mx-auto px-4">
          <p className="font-bold text-[#473469] mb-1">
            {t('footer.title')}
          </p>
          <p className="text-[11px] text-gray-500 mb-3">
            {t('footer.subtitle')}
          </p>
          <div className="flex items-center justify-center space-x-4 text-[11px] text-[#4C5E91] font-semibold">
            <button onClick={() => setIsPaletteModalOpen(true)} className="hover:underline">{t('footer.palette')}</button>
            <span>•</span>
            <button onClick={handleResetFilters} className="hover:underline">{t('footer.viewAll')}</button>
            <span>•</span>
            <button onClick={() => setIsAuthModalOpen(true)} className="hover:underline">
              {currentUser ? t('footer.profile') : t('footer.login')}
            </button>
          </div>
        </div>
      </footer>

    </div>

  );
}