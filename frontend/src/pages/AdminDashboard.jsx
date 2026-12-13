import { useState } from 'react'
import AppHeader from '../components/AppHeader.jsx'
import FleetPage from './admin/FleetPage.jsx'
import ReservationsPage from './admin/ReservationsPage.jsx'
import ContractsPage from './admin/ContractsPage.jsx'

export default function AdminDashboard({ user, onLogout }) {
  const [activeView, setActiveView] = useState('fleet')

  return (
    <div className="app-shell">
      <AppHeader
        activeView={activeView}
        onLogout={onLogout}
        onNavigate={setActiveView}
        user={user}
      />
      <main className="page-container">
        {activeView === 'fleet' && <FleetPage />}
        {activeView === 'reservations' && <ReservationsPage />}
        {activeView === 'contracts' && <ContractsPage />}
      </main>
      <footer className="app-footer">
        <span>Renta-Ruedas · Administración</span><span>Catálogo demostrativo · Programación 2</span>
      </footer>
    </div>
  )
}
