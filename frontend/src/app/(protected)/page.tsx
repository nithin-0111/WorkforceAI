import Link from "next/link";

const sections = ["Overview", "Employees", "Departments", "Attendance", "Leave"];

export default function Home() {
  return (
    <div className="shell">
      <aside className="sidebar">
        <Link className="brand" href="/">WorkforceAI</Link>
        <nav aria-label="Main navigation">
          <p className="nav-label">Workspace</p>
          {sections.map((section, index) => (
            <a className={`nav-item${index === 0 ? " active" : ""}`} href="#" key={section}>
              {section}
            </a>
          ))}
        </nav>
      </aside>
      <div className="main">
        <header className="topbar"><strong>Overview</strong><small>Workspace foundation</small></header>
        <main className="content">
          <span className="eyebrow">Workforce overview</span>
          <h1>Welcome to WorkforceAI</h1>
          <p className="intro">Your workforce management workspace is ready to be built.</p>
          <section className="status-card" aria-label="Setup status">
            <div className="status-row"><span className="status-dot" aria-hidden="true" />Project foundation</div>
            <p className="status-note">The frontend is connected to the project shell. Workforce data and operational features will appear as later milestones are implemented.</p>
          </section>
        </main>
      </div>
    </div>
  );
}
