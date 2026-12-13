export default function AppHeader({ user, activeView, onNavigate, onLogout }) {
  return (
    <header className="topbar">
      <a className="brand" href="/" aria-label="Renta-Ruedas, inicio">
        <span className="brand-mark" aria-hidden="true">R-D</span>
        <span>Renta<span className="brand-accent">-Ruedas</span></span>
      </a>
      <nav className="main-nav" aria-label="Navegacion principal">
        {user.role === 'client' ? (
          <>
            <button
              className={activeView === 'recommend' ? 'nav-link active' : 'nav-link'}
              onClick={() => onNavigate('recommend')}
            >
              Explorar autos
            </button>
            <button
              className={activeView === 'reservations' ? 'nav-link active' : 'nav-link'}
              onClick={() => onNavigate('reservations')}
            >
              Mis reservas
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
