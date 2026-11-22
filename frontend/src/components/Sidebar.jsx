import { NavLink, useLocation } from "react-router-dom";

export default function Sidebar() {
  const { pathname } = useLocation();
  const match = pathname.match(/^\/reports\/(\d+)/);
  const rawId = match ? match[1] : localStorage.getItem("ff_last_report");
  const id = rawId && rawId !== "undefined" && rawId !== "null" ? rawId : null;
  const link = ({ isActive }) => (isActive ? "active" : undefined);
  return (
    <aside className="sidebar" aria-label="Sections">
      <NavLink to="/dashboard" className={link}>Home</NavLink>
      <NavLink to="/new" className={link}>Understand My Idea</NavLink>
      {id && (
        <div className="group">
          <span className="group-title">Current Startup Analysis</span>
          <NavLink end to={`/reports/${id}`} className={link}>Startup Overview</NavLink>
          <NavLink to={`/reports/${id}/market`} className={link}>Market Research</NavLink>
          <NavLink to={`/reports/${id}/competitors`} className={link}>Competitors</NavLink>
          <NavLink to={`/reports/${id}/forecast`} className={link}>Financial Plan</NavLink>
          <NavLink to={`/reports/${id}/roadmap`} className={link}>What Should I Do Next?</NavLink>
        </div>
      )}
      <NavLink to="/saved" className={link}>My Reports</NavLink>
      <NavLink to="/feedback" className={link}>Share Feedback</NavLink>
      <NavLink to="/settings" className={link}>Settings</NavLink>
    </aside>
  );
}
