import { UserPlus } from "lucide-react";
import Page from "../components/Page";
import { Button } from "../components/ui/button";

export default function Register() {
  return (
    <Page title="Register as a resident">
      <main id="main">
        <div className="wrap page-wrap">
          <a className="back-link" href="/">← Back to overview</a>
          <section className="surface form-surface mx-auto mt-6 max-w-xl">
            <div className="card-heading">
              <span className="section-icon" aria-hidden="true"><UserPlus /></span>
              <h1>Register as a resident</h1>
            </div>
            <p>Use a fictional email and a unique test password. Email verification and sign-in are not available yet.</p>
            <form id="signup-form" method="post">
              <label>
                Email address
                <input id="signup-email" type="email" dir="ltr" autoComplete="off"
                  placeholder="resident@example.org" maxLength={254} required />
              </label>
              <label>
                Password
                <input id="signup-password" type="password" dir="auto" autoComplete="new-password"
                  aria-describedby="password-help" required />
              </label>
              <p className="field-hint" id="password-help">Use 15 to 128 characters.</p>
              <Button type="submit">Request registration</Button>
            </form>
            <p id="demo-error" role="alert" className="error-message" />
            <p id="signup-result" role="status" />
            <a className="back-link mt-4" href="/demo/submit">Continue as guest</a>
          </section>
        </div>
      </main>
    </Page>
  );
}
