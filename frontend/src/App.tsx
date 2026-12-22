import { useEffect } from "react";
import { Route, Routes, useLocation } from "react-router-dom";
import {
  ArrowRight,
  FlaskConical,
  LoaderCircle,
  LockKeyhole,
  RotateCcw,
} from "lucide-react";
import NavBar from "./components/NavBar";
import Editor from "./components/Editor";
import Flight from "./components/Flight";
import MatchReport from "./pages/MatchReport";
import ProjectLibrary from "./pages/ProjectLibrary";
import { useMatch, type MatchState } from "./hooks/useMatch";

function Matcher({ model }: { model: MatchState }) {
  return (
    <main className="wrap matcher">
      <div className="hero">
        <div>
          <h1>
            Skill gap{" "}
            <span>
              analyzer
              <svg
                viewBox="0 0 200 15"
                preserveAspectRatio="none"
                aria-hidden="true"
              >
                <path
                  fill="currentColor"
                  d="M1 9C34 2 143-3 198 5Q202 7 198 9C135 6 65 8 5 14Q0 15 1 9"
                />
              </svg>
            </span>
          </h1>
          <p>
            Compare your résumé with a job description and get a personalized
            project plan.
          </p>
        </div>
        <Flight />
      </div>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void model.compare();
        }}
        noValidate
      >
        <div className="editors">
          <Editor kind="resume_text" model={model} />
          <Editor kind="job_text" model={model} />
        </div>
        <div className="actions">
          <button type="button" className="secondary" onClick={model.sample}>
            <FlaskConical />
            Try sample
          </button>
          <button type="button" className="clear" onClick={model.clear}>
            <RotateCcw />
            Clear
          </button>
          <button type="submit" className="primary" disabled={!!model.busy}>
            {model.busy === "compare" ? (
              <>
                Comparing…
                <LoaderCircle className="spin" />
              </>
            ) : (
              <>
                Compare skills
                <ArrowRight />
              </>
            )}
          </button>
        </div>
      </form>
      {model.error && (
        <div className="error" id="form-error" role="alert">
          {model.error}
          {model.retry && (
            <button className="small" onClick={model.retry}>
              Retry
            </button>
          )}
        </div>
      )}
      {model.sampleActive && (
        <p role="status" className="sample">
          Synthetic sample loaded. Edit either text or compare the example.
        </p>
      )}
      {model.report ? (
        <MatchReport model={model} report={model.report} />
      ) : (
        <p className="privacy">
          <LockKeyhole />
          DOXA uses your text for this comparison only.
        </p>
      )}
    </main>
  );
}
export default function App() {
  const model = useMatch();
  const { pathname } = useLocation();
  useEffect(() => {
    document.title =
      "DOXA · " +
      (pathname === "/projects" ? "Project library" : "Skill gap analyzer");
    window.scrollTo(0, 0);
  }, [pathname]);
  return (
    <>
      <NavBar />
      <Routes>
        <Route path="/projects" element={<ProjectLibrary />} />
        <Route path="*" element={<Matcher model={model} />} />
      </Routes>
    </>
  );
}
