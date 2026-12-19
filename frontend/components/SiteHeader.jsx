import LanguageSwitch from "./LanguageSwitch";

const links = [
  ["/", "Overview"],
  ["/demo/submit", "Submit a complaint"],
  ["/demo/track", "Track a complaint"],
  ["/demo/staff", "Staff workspace"],
];

export default function SiteHeader({ active }) {
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <header className="site-header">
        <div className="header-inner">
          <a aria-label="ResolveAI home" className="brand" href="/">
            <span aria-hidden="true" className="brand-mark">
              r<span>.</span>
            </span>
            Resolve<span>AI</span>
          </a>
          <nav aria-label="Main navigation">
            {links.map(([href, label]) => (
              <a
                key={href}
                href={href}
                aria-current={active === href ? "page" : undefined}
              >
                {label}
              </a>
            ))}
          </nav>
          <span className="demo-badge">
            <span aria-hidden="true">●</span> LOCAL DEMO
          </span>
          <LanguageSwitch />
        </div>
      </header>
    </>
  );
}
