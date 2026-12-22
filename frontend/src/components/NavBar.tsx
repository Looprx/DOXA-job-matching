import {
  CircleHelp,
  FolderOpen,
  Moon,
  ScanSearch,
  Sun,
  X,
  FileText,
  ListChecks,
  Hammer,
} from "lucide-react";
import { NavLink, Link } from "react-router-dom";
import { useRef, useState } from "react";

export default function NavBar() {
  const [dark, setDark] = useState(false);
  const help = useRef<HTMLDialogElement>(null);
  return (
    <>
      <header className="topbar">
        <div className="wrap nav-inner">
          <Link to="/" className="wordmark" aria-label="DOXA home">
            <img src="/doxa.svg" width="39" height="39" alt="" />
            DOXA
          </Link>
          <nav aria-label="Main">
            <NavLink to="/">
              <ScanSearch />
              Skill matcher
            </NavLink>
            <NavLink to="/projects">
              <FolderOpen />
              Project library
            </NavLink>
          </nav>
          <div className="nav-tools">
            <button
              onClick={() => help.current?.showModal()}
              aria-label="How it works"
            >
              <CircleHelp />
              <span>How it works</span>
            </button>
            <span className="rule" />
            <button
              className="theme"
              onClick={() => {
                document.documentElement.dataset.theme = dark
                  ? "light"
                  : "dark";
                setDark(!dark);
              }}
              aria-label={dark ? "Use light mode" : "Use dark mode"}
            >
              {dark ? <Sun /> : <Moon />}
            </button>
          </div>
        </div>
      </header>
      <dialog
        ref={help}
        aria-labelledby="how-title"
        onClick={(e) => {
          if (e.target === help.current) help.current?.close();
        }}
      >
        <div className="help-body">
          <div className="row">
            <h2 id="how-title">How it works</h2>
            <button
              className="icon"
              aria-label="Close"
              onClick={() => help.current?.close()}
            >
              <X />
            </button>
          </div>
          <section>
            <FileText />
            <div>
              <h3>Start with two texts</h3>
              <p>
                Paste a résumé and job description or try the sample. A local
                dictionary checks for skills and their aliases. Use “Required”
                and “Preferred” headings to separate the two lists.
              </p>
            </div>
          </section>
          <section>
            <ListChecks />
            <div>
              <h3>Review the matches</h3>
              <p>
                Check the source snippets and correct any skills. Coverage
                counts distinct required skills that appear in your résumé or
                that you confirm. Preferred skills stay outside the calculation.
              </p>
            </div>
          </section>
          <section>
            <Hammer />
            <div>
              <h3>Build your evidence</h3>
              <p>
                Choose a project for a gap, follow the steps and test the
                result. Coverage describes this list of requirements. It cannot
                measure ability or predict hiring.
              </p>
            </div>
          </section>
          <p className="notice">
            The DOXA server processes your input for this request only. Refresh
            or clear the form to remove your session text. Run DOXA on your
            computer to keep processing on that device.
          </p>
        </div>
      </dialog>
    </>
  );
}
