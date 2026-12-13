export default function Notice({ children, variant = 'error' }) {
  if (!children) return null
  return (
    <div className={`notice notice-${variant}`} role="status">
      {children}
    </div>
  )
}
