import BrandLogo from './BrandLogo.jsx'

export default function AppHeader({ user, activeView, onNavigate, onLogout }) {
  return (
    <header className="topbar">
      <a className="brand" href="/" aria-label="Renta-Ruedas, inicio">
        <BrandLogo className="brand-logo-header" />
      </a>
      <nav className="main-nav" aria-label="Navegacion principal">
        {user.role === 'client' ? (
          <>
            <button
              className={activeView === 'home' ? 'nav-link active' : 'nav-link'}
              onClick={() => onNavigate('home')}
            >
              Inicio
            </button>
            <button
              className={activeView === 'recommend' ? 'nav-link active' : 'nav-link'}
              onClick={() => onNavigate('recommend')}
            >
              Recomendador
            </button>
            <button
              className={activeView === 'reservations' ? 'nav-link active' : 'nav-link'}
              onClick={() => onNavigate('reservations')}
            >
              Mis reservas
            </button>
            <button
              className={activeView === 'profile' ? 'nav-link active' : 'nav-link'}
              onClick={() => onNavigate('profile')}
            >
              Mi perfil
            </button>
          </>
        ) : (
          <>
            {['fleet', 'reservations', 'contracts'].map((view) => (
              <button
                className={activeView === view ? 'nav-link active' : 'nav-link'}
                key={view}
                onClick={() => onNavigate(view)}
              >
                {view === 'fleet' ? 'Flota' : view === 'reservations' ? 'Reservas' : 'Contratos'}
              </button>
            ))}
          </>
        )}
      </nav>
      <div className="account">
        <span className="account-name">{user.full_name}</span>
        <button className="button button-quiet button-small" onClick={onLogout}>
          Salir
        </button>
      </div>
    </header>
  )
}
