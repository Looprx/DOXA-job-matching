import { Search, X } from "lucide-react";
import { useEffect, useState } from "react";
import { projects } from "../api/matches";
import Projects from "../components/Projects";
import type { Library } from "../types/match";

export default function ProjectLibrary() {
  const [library, setLibrary] = useState<Library>();
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const ctrl = new AbortController();
    projects(ctrl.signal)
      .then((data) => {
        if (!ctrl.signal.aborted) setLibrary(data);
      })
      .catch((e) => {
        if (!ctrl.signal.aborted) setError(e.message);
      });
    return () => ctrl.abort();
  }, [attempt]);
  const q = search.trim().toLowerCase();
  const items =
    library?.projects.filter((p) =>
      [
        p.title,
        ...p.skills,
        ...p.skills.map((s) => library.display_names[s] ?? s),
      ].some((s) => s.toLowerCase().includes(q)),
    ) ?? [];
  return (
    <main className="wrap library">
      <h1>Project library</h1>
      <p>
        Explore hands-on projects by skill. Open a project to see its steps and
        completion check.
      </p>
      <div className="search">
        <Search />
        <input
          aria-label="Search projects"
          placeholder="Search by title or skill…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        {search && (
          <button aria-label="Clear search" onClick={() => setSearch("")}>
            <X />
          </button>
        )}
      </div>
      {error ? (
        <p role="alert">
          {error}{" "}
          <button
            className="small"
            onClick={() => {
              setError("");
              setAttempt(attempt + 1);
            }}
          >
            Retry
          </button>
        </p>
      ) : !library ? (
        <p role="status">Loading projects…</p>
      ) : (
        <>
          <p className="count" role="status">
            {items.length === 0
              ? "No projects found. Try another skill."
              : items.length + " project" + (items.length === 1 ? "" : "s")}
          </p>
          <Projects items={items} names={library.display_names} />
        </>
      )}
    </main>
  );
}
