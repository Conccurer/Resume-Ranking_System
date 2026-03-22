import { useNavigate } from "react-router-dom";

const audienceCards = [
  {
    title: "For Students",
    description:
      "Stand out with AI-powered resume analysis, stronger role targeting, and clearer next steps before you apply.",
    action: "Try For Free / Login",
    badge: "Student",
    icon: "ST",
    route: "/auth/student",
    tone: "student",
  },
  {
    title: "For Recruiters",
    description:
      "Rank candidates in seconds, uncover skill matches faster, and automate shortlist decisions with confidence.",
    action: "Access Platform / Login",
    badge: "Recruiter",
    icon: "RC",
    route: "/auth/recruiter",
    tone: "recruiter",
  },
];

const workflowSteps = [
  { title: "Upload", description: "Add resumes and job descriptions securely." },
  { title: "AI Analysis", description: "Extract skills, intent, and match quality." },
  { title: "Ranked List", description: "Review clear scores and shortlist faster." },
];

const featureCards = [
  {
    title: "Instant Skill Mapping",
    description: "Uncover hidden overlaps between resumes and job descriptions in a single pass.",
    accent: "violet",
  },
  {
    title: "Bias-Free Ranking",
    description: "Focus your evaluation on relevant skills and measurable fit signals.",
    accent: "teal",
  },
  {
    title: "Automated Scoring",
    description: "Receive consistent ranking outputs immediately after each upload.",
    accent: "green",
  },
  {
    title: "Smart Filtering",
    description: "Refine results by skill strength, relevance, and role alignment.",
    accent: "blue",
  },
];

const footerColumns = [
  {
    title: "Company",
    links: ["About Us", "Careers"],
  },
  {
    title: "Platform",
    links: ["Features", "How it Works", "Pricing"],
  },
  {
    title: "Legal",
    links: ["Privacy Policy", "Terms of Service"],
  },
  {
    title: "Social",
    links: ["LinkedIn", "Twitter", "Github"],
  },
];

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="landing-page">
      <div className="landing-backdrop" />

      <section className="landing-hero-panel">
        <header className="landing-topbar">
          <div className="landing-brand" onClick={() => navigate("/")} role="button" tabIndex={0}>
            <div className="landing-brand-mark">AI</div>
            <div>
              <h1>AI Resume Ranking</h1>
              <p>Smart candidate matching</p>
            </div>
          </div>

          <div className="landing-switches">
            <button type="button" className="landing-switch student" onClick={() => navigate("/auth/student")}>
              Student
            </button>
            <button type="button" className="landing-switch recruiter" onClick={() => navigate("/auth/recruiter")}>
              Recruiter
            </button>
          </div>
        </header>

        <div className="landing-hero-copy">
          <span className="landing-kicker">AI-powered screening and role matching</span>
          <h2 className="landing-title">AI Resume Ranking System</h2>
          <p className="landing-subtitle">
            Intelligent resume matching powered by AI to help students get noticed and recruiters move faster.
          </p>
        </div>

        <div className="landing-cards">
          {audienceCards.map((card) => (
            <article
              key={card.title}
              className={`landing-card ${card.tone}`}
              onClick={() => navigate(card.route)}
              role="button"
              tabIndex={0}
            >
              <div className="landing-card-header">
                <span className="landing-card-icon">{card.icon}</span>
                <span className="landing-card-badge">{card.badge}</span>
              </div>
              <h3>{card.title}</h3>
              <p>{card.description}</p>
              <button type="button">{card.action}</button>
            </article>
          ))}
        </div>

        <section className="landing-workflow">
          <div className="landing-workflow-copy">
            <span className="section-label">How It Works</span>
            <h3>From upload to ranking in three focused steps.</h3>
            <p>
              The workflow is designed to feel fast, explainable, and useful for both early applicants and hiring teams.
            </p>
          </div>

          <div className="landing-workflow-steps">
            {workflowSteps.map((step, index) => (
              <div key={step.title} className="workflow-step">
                <span className="workflow-step-number">0{index + 1}</span>
                <h4>{step.title}</h4>
                <p>{step.description}</p>
              </div>
            ))}
          </div>
        </section>
      </section>

      <section className="landing-features">
        <div className="landing-section-heading">
          <span className="section-label">Key Features & Benefits</span>
          <h3>Built for fair, fast, and skill-first hiring decisions.</h3>
        </div>

        <div className="landing-feature-grid">
          {featureCards.map((feature) => (
            <article key={feature.title} className={`feature-card ${feature.accent}`}>
              <span className="feature-card-glow" />
              <h4>{feature.title}</h4>
              <p>{feature.description}</p>
            </article>
          ))}
        </div>
      </section>

      <footer className="landing-footer">
        <div className="landing-footer-brand">
          <div className="landing-brand-mark small">AI</div>
          <span>AI Resume Ranking</span>
        </div>

        <div className="landing-footer-columns">
          {footerColumns.map((column) => (
            <div key={column.title} className="footer-column">
              <h4>{column.title}</h4>
              {column.links.map((link) => (
                <a key={link} href="/">
                  {link}
                </a>
              ))}
            </div>
          ))}
        </div>

        <div className="landing-footer-bottom">
          <span>© 2024 AI Resume Ranking. All rights reserved.</span>
        </div>
      </footer>
    </div>
  );
}
