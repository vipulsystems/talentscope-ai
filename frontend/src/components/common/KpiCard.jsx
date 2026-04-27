export default function KpiCard({ title, value }) {
  return (
    <div className="rd-card">
      <div className="rd-card-title">{title}</div>
      <div className="rd-card-value">{value}</div>
    </div>
  );
}