export default function ComplaintOverview() {
  return (
    <section
      aria-labelledby="analytics-title"
      className="analytics surface"
      hidden
      id="analytics"
    >
      <div className="analytics-heading">
        <div>
          <p className="micro-label">ALL DEMO COMPLAINTS</p>
          <h2 id="analytics-title">Complaint overview</h2>
        </div>
        <p className="field-hint">Queue filters only affect the list below.</p>
      </div>
      <div className="analytics-cards" id="analytics-cards"></div>
      <details open>
        <summary>Trends and workload</summary>
        <div className="analytics-charts">
          <section>
            <h3>New complaints · 7 days (UTC)</h3>
            <div id="intake-bars"></div>
          </section>
          <section>
            <h3>Open complaints by team</h3>
            <div id="team-bars"></div>
          </section>
        </div>
      </details>
    </section>
  );
}
