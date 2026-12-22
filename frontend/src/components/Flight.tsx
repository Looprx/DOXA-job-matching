/** An original folded plane and looping flight path. */
export default function Flight() {
  return (
    <svg
      className="flight"
      aria-hidden="true"
      viewBox="0 0 420 180"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <defs>
        <pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse">
          <circle cx="5" cy="5" r="1.2" fill="currentColor" stroke="none" />
        </pattern>
        <pattern
          id="hatch"
          width="5"
          height="5"
          patternUnits="userSpaceOnUse"
          patternTransform="rotate(30)"
        >
          <path d="M1 0v5" stroke="#1b2338" strokeWidth="1.7" />
        </pattern>
      </defs>
      <path
        d="M35 78h72v68H35zM319 62h82v87h-82z"
        fill="url(#dots)"
        stroke="none"
        opacity=".18"
      />
      <g strokeWidth="1.55" opacity=".42">
        <path d="M79 58h86m-75-6a10 10 0 0 1 13-8c1-20 32-21 35 0 6-3 13 1 15 8M133 64h13m-57 0h9" />
        <path d="M333 123h78m-69-6q2-10 13-8c4-18 27-18 30-1q12-2 15 9m-28 12h17m-50 0h5" />
      </g>
      <path
        d="M6 123C63 81 119 155 169 132C201 117 186 83 164 96C130 117 176 177 257 96"
        strokeWidth="2.25"
        strokeDasharray="6 7"
      />
      <g strokeWidth="2.5" stroke="#1d263b">
        <path fill="#ffcf45" d="M220 62 362 19 301 139 278 94Z" />
        <path fill="#ffde75" d="M220 62 362 19 268 83Z" />
        <path fill="#f5a919" d="m268 83 94-64-79 75-10 26z" />
        <path d="m273 120 19-12-9-14z" fill="#253048" />
        <path
          d="m268 83 94-64-79 75-10 26z"
          fill="url(#hatch)"
          strokeWidth="1.4"
        />
        <path d="M283 94 362 19 301 139Z" fill="#ffcb31" />
        <path d="m291 95 9 25M242 62l57-18" stroke="#fff1a9" strokeWidth="3" />
      </g>
      <g strokeWidth="2">
        <path
          d="M190 30q1 12 12 13-11 2-12 13-2-11-13-13 11-1 13-13Zm-80 85q1 9 10 10-9 1-10 10-1-9-10-10 9-1 10-10ZM372 61q1 10 11 11-10 1-11 11-1-10-11-11 10-1 11-11Z"
          fill="#ffcf45"
        />
        <path d="M238 128v10m-5-5h10m-181-49v10m-5-5h10M301 9v9m-4.5-4.5h9" />
      </g>
    </svg>
  );
}
