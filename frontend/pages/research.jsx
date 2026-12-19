import Page from "../components/Page";

export default function Research() {
  return (
    <Page title="ResolveAI · NYC311 research" research>
      <main id="main">
        <header>
          <div>
            <p className="eyebrow">RESOLVEAI / RESEARCH WORKSPACE</p>
            <h1>A clearer view of service requests.</h1>
            <p>NYC DOT · Pothole requests · Created January 2025</p>
          </div>
          <span className="badge">Independent portfolio prototype</span>
        </header>
        <aside id="notice" role="status">
          Loading local snapshot…
        </aside>
        <p id="error" role="alert"></p>
        <section className="panel">
          <h2>Want to submit or track a complaint?</h2>
          <p>
            <a href="/demo">Open the local demo complaint service</a>. Demo
            complaints stay separate from the genuine NYC records below and are
            not sent to an authority.
          </p>
        </section>
        <div id="research-data" hidden>
          <section
            aria-label="Snapshot overview"
            className="metrics"
            id="metrics"
          ></section>
          <section className="panel">
            <div className="heading">
              <div>
                <h2>Requests across the month</h2>
                <p>
                  Counts by creation date. Requests are not necessarily distinct
                  potholes.
                </p>
              </div>
              <span>January 2025</span>
            </div>
            <div
              aria-label="Daily request counts"
              className="chart"
              id="chart"
              role="img"
            ></div>
          </section>
          <section className="panel">
            <h2>Explore recorded requests</h2>
            <form id="filters">
              <label>
                Status
                <select id="status">
                  <option value="">All statuses</option>
                  <option>Closed</option>
                  <option>Pending</option>
                </select>
              </label>
              <label>
                Search records
                <input
                  dir="auto"
                  id="query"
                  maxLength="200"
                  placeholder="Request ID or agency description"
                />
              </label>
              <label className="check">
                <input id="flagged" type="checkbox" /> Needs interpretation
              </label>
              <button>Apply filters</button>
            </form>
            <p aria-live="polite" id="count"></p>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Request</th>
                    <th>Created at</th>
                    <th>Closed at</th>
                    <th>Status</th>
                    <th>Calendar hours*</th>
                    <th>Agency description / flags</th>
                  </tr>
                </thead>
                <tbody id="records"></tbody>
              </table>
            </div>
            <nav>
              <button disabled id="previous">
                Previous
              </button>
              <span id="page"></span>
              <button disabled id="next">
                Next
              </button>
            </nav>
            <p className="small">
              *Eligible recorded Closed cases only. A calendar-hour proxy
              includes waiting; it is not repair work time, a verified outcome
              or an SLA assessment.
            </p>
          </section>
          <section className="panel">
            <h2>Human review</h2>
            <p>
              Flags invite interpretation. They do not prove errors. Save a
              local note without changing any agency record or sending any
              message.
            </p>
            <form id="review">
              <label>
                Flagged request<select id="review-id" required></select>
              </label>
              <label>
                Decision
                <select id="decision">
                  <option value="reviewed">Reviewed</option>
                  <option value="needs_followup">Needs follow-up</option>
                  <option value="dismissed">Dismissed</option>
                </select>
              </label>
              <label>
                Reason (no personal information)
                <textarea
                  dir="auto"
                  id="note"
                  maxLength="500"
                  minLength="3"
                  required
                ></textarea>
              </label>
              <button disabled>Save local review note</button>
            </form>
            <p aria-live="polite" id="saved"></p>
            <h3>Local review history</h3>
            <ul id="history"></ul>
          </section>
        </div>
        <footer>
          Snapshot-based research · No agency affiliation · No automated
          operational decisions · <a href="/openapi.json">API schema</a>
        </footer>
      </main>
    </Page>
  );
}
