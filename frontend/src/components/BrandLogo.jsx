export default function BrandLogo({ className = '' }) {
  return (
    <img
      alt="RentaRuedas. Alquilá. Conducí. Disfrutá."
      className={`brand-logo ${className}`.trim()}
      src="/images/brand/rentaruedas-logo.png"
    />
  )
}
