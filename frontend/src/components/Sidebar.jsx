import { NavLink, useLocation } from "react-router-dom";

export default function Sidebar() {
  const { pathname } = useLocation();
  const match = pathname.match(/^\/reports\/(\d+)/);
  const rawId = match ? match[1] : localStorage.getItem("ff_last_report");
  const id = rawId && rawId !== "undefined" && rawId !== "null" ? rawId : null;
  const link = ({ isActive }) => (isActive ? "active" : undefined);
  return (
    <aside className="sidebar" aria-label="Sections">
      <NavLink to="/dashboard" className={link}>Dashboard</NavLink>
      <NavLink to="/new" className={link}>New idea</NavLink>
      {id && (
        <div className="group">
          <span className="group-title">Current report</span>
          <NavLink end to={`/reports/${id}`} className={link}>Scores</NavLink>
          <NavLink to={`/reports/${id}/market`} className={link}>Market</NavLink>
          <NavLink to={`/reports/${id}/competitors`} className={link}>Competitors</NavLink>
          <NavLink to={`/reports/${id}/forecast`} className={link}>Revenue scenario</NavLink>
          <NavLink to={`/reports/${id}/roadmap`} className={link}>Roadmap</NavLink>
        </div>
      )}
      <NavLink to="/saved" className={link}>Saved reports</NavLink>
    </aside>
  );
}
